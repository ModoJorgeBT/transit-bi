-- T-034: one immutable content-group summary per source, not a deletion policy.
CREATE TABLE ops.DuplicateContent (
 source_file_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.SourceFile(source_file_id),
 record_hash BINARY(32) NOT NULL, occurrences BIGINT NOT NULL CHECK(occurrences>1),
 PRIMARY KEY(source_file_id,record_hash)
);
GRANT SELECT,INSERT ON OBJECT::ops.DuplicateContent TO transit_worker_role;
