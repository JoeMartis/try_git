WGU / OSMT CI dataset - usable export

Source file: fixed_ci_dataset.sql.txt

What is included:
- fixed_ci_dataset.sql: same SQL data, renamed as .sql and wrapped with SET FOREIGN_KEY_CHECKS=0/1 for easier MySQL/MariaDB import.
- skills_readable.csv: human-friendly joined table with skill name, statement, collections, keywords, and job codes.
- terms_keywords.csv: all keywords/terms from the Keyword table.
- One CSV per SQL table: AuditLog, Collection, CollectionSkills, JobCode, Keyword, RichSkillDescriptor, RichSkillJobCodes, RichSkillKeywords, flyway_schema_history.

Row counts:
- AuditLog: 3128
- Collection: 9
- CollectionSkills: 728
- JobCode: 2519
- Keyword: 4169
- RichSkillDescriptor: 1265
- RichSkillJobCodes: 15369
- RichSkillKeywords: 21962
- flyway_schema_history: 11
- skills_readable.csv: 1265

Notes:
- The SQL file contains INSERT and DELETE statements but does not create table schemas. Import it into an existing matching OSMT database/schema.
- The CSV files are easier for browsing, filtering, or feeding into another tool.
