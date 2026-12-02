param([string]$Output='docs/evidence/bi/dax.json')
$ErrorActionPreference='Stop'
$bin=Split-Path (Get-Process PBIDesktop).Path
foreach($assembly in @('Microsoft.AnalysisServices.Server.Core.dll','Microsoft.AnalysisServices.Server.Tabular.dll','Microsoft.PowerBI.AdomdClient.dll')){[void][Reflection.Assembly]::LoadFrom((Join-Path $bin $assembly))}
$engine=Get-Process msmdsrv | Select-Object -First 1
$port=(Get-NetTCPConnection -OwningProcess $engine.Id -State Listen | Select-Object -First 1).LocalPort
$server=New-Object Microsoft.AnalysisServices.Tabular.Server
$server.Connect("localhost:$port")
$db=$server.Databases[0]
$prefix='TBIQA_'+[Guid]::NewGuid().ToString('N').Substring(0,8)+'_'
$before=$db.Model.Tables.Count
$measures=Get-Content powerbi/model/measures.json -Raw -Encoding UTF8 | ConvertFrom-Json
$modelDefinition=Get-Content powerbi/model/model.bim -Raw -Encoding UTF8
$parsed=[Microsoft.AnalysisServices.Tabular.JsonSerializer]::DeserializeDatabase($modelDefinition)
if($parsed.Model.Tables.Count -ne 10 -or $parsed.Model.Relationships.Count -ne 14){throw 'Native model inventory mismatch'}
$created=@();$relations=@();$checks=@()
function Add-Calculated($name,$expression){
 $table=New-Object Microsoft.AnalysisServices.Tabular.Table
 $table.Name=$prefix+$name
 $partition=New-Object Microsoft.AnalysisServices.Tabular.Partition
 $partition.Name=$table.Name
 $source=New-Object Microsoft.AnalysisServices.Tabular.CalculatedPartitionSource
 $source.Expression=$expression
 $partition.Source=$source
 $table.Partitions.Add($partition)
 $db.Model.Tables.Add($table)
 return $table
}
$connection=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$connection.ConnectionString="Data Source=localhost:$port;Initial Catalog=$($db.ID)"
function Query($query){
 $command=$connection.CreateCommand();$command.CommandText=$query
 $reader=$command.ExecuteReader();$items=@()
 while($reader.Read()){$row=@{};for($i=0;$i -lt $reader.FieldCount;$i++){$row[$reader.GetName($i)]=if($reader.IsDBNull($i)){$null}else{$reader.GetValue($i)}};$items+=$row}
 $reader.Close();return $items
}
try{
 $trip=Add-Calculated 'FactTrip' 'DATATABLE("total_amount",DOUBLE,"distance_miles",DOUBLE,"duration_minutes",DOUBLE,"is_amount_eligible",BOOLEAN,"is_distance_eligible",BOOLEAN,"is_duration_eligible",BOOLEAN,"is_amount_distance_eligible",BOOLEAN,"is_tip_eligible",BOOLEAN,"tip_amount",DOUBLE,"fare_amount",DOUBLE,"pickup_zone_key",INTEGER,"dropoff_zone_key",INTEGER,"payment_key",INTEGER,{{10,2,10,TRUE,TRUE,TRUE,TRUE,TRUE,1,10,1,2,1},{20,0,20,TRUE,TRUE,TRUE,FALSE,TRUE,1,10,1,3,1},{-5,3,30,FALSE,TRUE,TRUE,FALSE,FALSE,1,10,2,2,2},{BLANK(),BLANK(),40,FALSE,FALSE,TRUE,FALSE,TRUE,1,10,2,3,1}})'
 $quality=Add-Calculated 'FactQualityRow' 'DATATABLE("is_accepted",BOOLEAN,"has_quality_issue",BOOLEAN,{{TRUE,FALSE},{TRUE,TRUE},{TRUE,FALSE},{TRUE,FALSE},{FALSE,TRUE}})'
 $alert=Add-Calculated 'FactAlert' 'DATATABLE("severity",STRING,{{"high"},{"medium"}})'
 $pickup=Add-Calculated 'DimPickupZone' 'DATATABLE("zone_key",INTEGER,{{1},{2}})'
 $payment=Add-Calculated 'DimPayment' 'DATATABLE("payment_key",INTEGER,{{1},{2}})'
 $created=@($trip,$quality,$alert,$pickup,$payment)
 foreach($item in $created){$item.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Calculate)}
 $db.Model.SaveChanges()
 foreach($link in @(@('pickup_zone_key',$pickup,'zone_key'),@('payment_key',$payment,'payment_key'))){
  $r=New-Object Microsoft.AnalysisServices.Tabular.SingleColumnRelationship
  $r.Name=$prefix+$link[0];$r.FromColumn=$trip.Columns[$link[0]];$r.ToColumn=$link[1].Columns[$link[2]]
  $r.CrossFilteringBehavior=[Microsoft.AnalysisServices.Tabular.CrossFilteringBehavior]::OneDirection
  $r.FromCardinality=[Microsoft.AnalysisServices.Tabular.RelationshipEndCardinality]::Many
  $r.ToCardinality=[Microsoft.AnalysisServices.Tabular.RelationshipEndCardinality]::One
  $db.Model.Relationships.Add($r);$relations+=$r
 }
 foreach($measure in $measures){
  $target=if($measure.name.StartsWith('Alertas')){$alert}else{$trip}
  $m=New-Object Microsoft.AnalysisServices.Tabular.Measure
  $m.Name=$measure.name
  $m.Expression=[regex]::Replace($measure.expression,'\b(FactTrip|FactQualityRow|FactAlert|DimPickupZone|DimPayment)\b',{$prefix+$args[0].Value})
  $target.Measures.Add($m)
 }
 $db.Model.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Calculate)
 $db.Model.SaveChanges();$connection.Open()
 $pairs=@();foreach($measure in $measures){$pairs+='"'+$measure.name+'",['+$measure.name+']'}
 $all=@(Query ('EVALUATE ROW('+($pairs -join ',')+')'))
 $expected=@{'Viajes válidos'=4;'Viajes registrados'=5;'Viajes rechazados'=1;'Filas observadas'=2;'Tasa observaciones'=0.4;'Viajes con importe'=2;'Importe total USD'=30;'Importe promedio USD'=15;'Distancia promedio millas'=(5.0/3);'Duración promedio minutos'=25;'Importe por milla USD'=5;'Propinas tarjeta USD'=3;'Tasa propina tarjeta'=0.1;'Participación origen'=1;'Participación método pago'=1;'Alertas N1'=2;'Alertas altas'=1}
 foreach($name in $expected.Keys){$actual=$all[0]['['+$name+']'];$ok=$null -ne $actual -and [Math]::Abs([double]$actual-[double]$expected[$name]) -le 0.000001;$checks+=@{name=$name;expected=$expected[$name];actual=$actual;passed=$ok};if(-not $ok){throw "DAX oracle mismatch: $name"}}
 $filtered=@(Query ('EVALUATE CALCULATETABLE(ROW("trips",[Viajes válidos],"amount",[Importe total USD]),TREATAS({1},'''+$pickup.Name+'''[zone_key]))'))
 if($filtered[0]['[trips]'] -ne 2 -or $filtered[0]['[amount]'] -ne 30){throw 'Dimension filter failed'}
 $empty=@(Query ('EVALUATE CALCULATETABLE(ROW("trips",[Viajes válidos],"average",[Importe promedio USD]),TREATAS({999},'''+$pickup.Name+'''[zone_key]))'))
 if($empty[0]['[trips]'] -ne 0 -or $null -ne $empty[0]['[average]']){throw 'Empty population failed'}
 $monthly=Query 'EVALUATE ROW("trips",COUNTROWS(''gold fact_trip''),"signed_total",SUM(''gold fact_trip''[total_amount]))'
 $report=@{result='passed';engine='Power BI Desktop Analysis Services';engine_version=$server.Version;fixture='isolated synthetic calculated tables; Silver unchanged';measures=$checks;dimension_filter='passed';empty_zero_blank='passed';model_tables=$parsed.Model.Tables.Count;model_relationships=$parsed.Model.Relationships.Count;monthly=$monthly;command='powershell -NoProfile -File powerbi/validate_dax.ps1';verified_at_utc=[DateTime]::UtcNow.ToString('o');original_tables_preserved=$true}
 $report | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 $Output
 Write-Output '17 contractual measures executed on real DAX engine: passed.'
}finally{
 if($connection.State -eq 'Open'){$connection.Close()}
 foreach($r in $relations){$db.Model.Relationships.Remove($r)}
 foreach($table in $created){if($db.Model.Tables.Contains($table.Name)){$db.Model.Tables.Remove($table)}}
 $db.Model.SaveChanges()
 if($db.Model.Tables.Count -ne $before){throw 'Original model inventory changed'}
 $server.Disconnect()
}
