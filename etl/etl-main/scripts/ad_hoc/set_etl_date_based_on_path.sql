-- This is to convert the date from the path to the etl_job_id and created and last_modified fields
-- Used only to backfill data from Archive

-- WARNING! DO NOT RUN. THIS HAD TO BE RAN ONLY ONCE. RUNNING IT AGAIN MIGHT SCREW UP YOUR DATA

UPDATE src_clinops_reports.edcts

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;

UPDATE src_clinops_reports.edcnts

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;
            
UPDATE src_clinops_reports.pre_screening_status

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;
            
            
UPDATE src_clinops_reports.randomization_report

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;
           
UPDATE src_clinops_reports.screening_report

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;         

UPDATE src_clinops_reports.site_status_summary

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(
                        (
                            SELECT CONCAT(
                                EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                                LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                                LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                                LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                                LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                            ) 
                            FROM (
                                SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                            ) AS subquery
                        )
                    )
                ),
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(
                    (
                        SELECT CONCAT(
                            EXTRACT(YEAR FROM date_part)::TEXT, '-', 
                            LPAD(EXTRACT(MONTH FROM date_part)::TEXT, 2, '0'), '-', 
                            LPAD(EXTRACT(DAY FROM date_part)::TEXT, 2, '0'), 'T', 
                            LPAD(EXTRACT(HOUR FROM date_part)::TEXT, 2, '0'), ':', 
                            LPAD(EXTRACT(MINUTE FROM date_part)::TEXT, 2, '0'), ':00+00:00'
                        ) 
                        FROM (
                            SELECT TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI') AS date_part
                        ) AS subquery
                    )
                )
            ),
             etl_job_id = TO_CHAR( TO_TIMESTAMP(SUBSTRING(data->'_file_fetcher_info'->'f'->>'original_path' FROM '[0-9]{4}/[0-9]{2}/[0-9]{2}/[0-9]{2}/[0-9]{2}'), 'YYYY/MM/DD/HH24/MI'), 'YYYY-MM-DD HH24:MI:SS')
            ;            

-- This is to convert the date from the path to the etl_job_id and created and last_modified fields

UPDATE src_clinops_reports.edcts

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;

UPDATE src_clinops_reports.edcnts

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;
            
UPDATE src_clinops_reports.pre_screening_status

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;
            
            
UPDATE src_clinops_reports.randomization_report

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;
           
UPDATE src_clinops_reports.screening_report

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;  

UPDATE src_clinops_reports.site_status_summary

SET data =  jsonb_set(
                jsonb_set(
                    data,
                    '{_file_fetcher_info, f, created}',
                    to_jsonb(now())
                    )
                ,
                '{_file_fetcher_info, f, last_modified}',
                to_jsonb(now())
            ),
             etl_job_id = TO_CHAR(now(), 'YYYY-MM-DD HH24:MI:SS')
            where etl_job_id is null;
            ;     