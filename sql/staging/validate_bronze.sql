/* Read-only validation for the original 00/01 package, before Silver/Gold exist.
   OB-001/OB-002; RF-002/RF-003/RF-008; partial T-016/T-033/T-078.
   Run after the load transaction has committed. Never runs 02 through 05. */
USE TransitBI;
GO
SET NOCOUNT ON;
GO

-- Count and source-position reconciliation per registered file.
SELECT
    a.file_id,
    a.file_name,
    a.source_month,
    a.sha256,
    a.expected_rows,
    a.loaded_rows,
    COUNT_BIG(b.source_row) AS bronze_rows,
    MIN(b.source_row) AS first_source_row,
    MAX(b.source_row) AS last_source_row,
    CASE WHEN a.expected_rows = a.loaded_rows
              AND a.loaded_rows = COUNT_BIG(b.source_row)
              AND MIN(b.source_row) = 1
              AND MAX(b.source_row) = a.expected_rows
         THEN 'OK' ELSE 'REVIEW' END AS reconciliation
FROM audit.ingestion_file AS a
LEFT JOIN bronze.yellow_trip_raw AS b ON a.file_id = b.file_id
GROUP BY a.file_id, a.file_name, a.source_month, a.sha256,
         a.expected_rows, a.loaded_rows
ORDER BY a.file_id;
GO

-- The enabled unique composite PK plus count/range prove position continuity.
SELECT i.name AS primary_key_name, i.is_unique, i.is_disabled,
       ic.key_ordinal, c.name AS key_column
FROM sys.indexes AS i
JOIN sys.index_columns AS ic
  ON i.object_id = ic.object_id AND i.index_id = ic.index_id
JOIN sys.columns AS c
  ON ic.object_id = c.object_id AND ic.column_id = c.column_id
WHERE i.object_id = OBJECT_ID(N'bronze.yellow_trip_raw')
  AND i.is_primary_key = 1 AND ic.key_ordinal > 0
ORDER BY ic.key_ordinal;
GO

SELECT name AS foreign_key_name, is_disabled, is_not_trusted
FROM sys.foreign_keys
WHERE parent_object_id = OBJECT_ID(N'bronze.yellow_trip_raw')
  AND referenced_object_id = OBJECT_ID(N'audit.ingestion_file');
GO

SELECT COUNT_BIG(*) AS orphan_rows
FROM bronze.yellow_trip_raw AS b
LEFT JOIN audit.ingestion_file AS a ON a.file_id = b.file_id
WHERE a.file_id IS NULL;
GO

SELECT run_id, file_id, layer, processed_rows, finished_at_utc
FROM audit.etl_run
WHERE layer = 'bronze'
ORDER BY run_id;
GO
