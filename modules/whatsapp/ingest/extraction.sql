BEGIN;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_status text NOT NULL DEFAULT 'pending';
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_method text;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_version text;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_sha256 text;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extracted_at timestamptz;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_error text;
ALTER TABLE attachments ADD COLUMN IF NOT EXISTS extraction_notes text;
CREATE INDEX IF NOT EXISTS attachments_extraction_queue_idx ON attachments(extraction_status,attachment_id) WHERE status='archived';
CREATE INDEX IF NOT EXISTS attachments_text_fts_idx ON attachments USING gin(to_tsvector('portuguese',coalesce(extracted_text,''))) WHERE status='archived' AND extraction_status IN ('extracted','partial');
CREATE OR REPLACE VIEW vw_attachment_content AS
SELECT v.*,a.extraction_status,a.extraction_method,a.extraction_version,a.extraction_sha256,a.extracted_at,a.extraction_error,a.extraction_notes,
length(a.extracted_text) AS text_characters
FROM vw_message_attachments v JOIN attachments a USING (attachment_id)
WHERE a.status='archived';
COMMIT;

BEGIN;
CREATE INDEX IF NOT EXISTS messages_body_fts_idx ON messages USING gin(to_tsvector('portuguese',coalesce(body,''))) WHERE NOT revoked;
CREATE OR REPLACE FUNCTION search_watchtower(p_query text,p_chat text DEFAULT NULL,p_limit integer DEFAULT 50)
RETURNS TABLE(result_type text,session text,message_id text,chat_name text,sent_at timestamptz,sender_name text,attachment_id bigint,filename text,storage_path text,method text,score real,snippet text)
LANGUAGE sql STABLE SECURITY INVOKER AS $$
WITH q AS (SELECT websearch_to_tsquery('portuguese',p_query) AS query),
hits AS (
 SELECT 'message'::text AS result_type,m.session,m.message_id,coalesce(nullif(c.name,''),m.conversation_id) AS chat_name,
 m.sent_at,coalesce(nullif(n.name,''),nullif(n.push_name,''),m.sender_id) AS sender_name,
 NULL::bigint AS attachment_id,NULL::text AS filename,NULL::text AS storage_path,'message_body'::text AS method,
 ts_rank(to_tsvector('portuguese',coalesce(m.body,'')),q.query) AS score,
 ts_headline('portuguese',m.body,q.query,'MaxWords=35, MinWords=10, MaxFragments=2, StartSel=[, StopSel=]') AS snippet
 FROM messages m CROSS JOIN q
 LEFT JOIN chat_names c ON c.session=m.session AND c.chat_id=m.conversation_id
 LEFT JOIN contact_names n ON n.session=m.session AND n.contact_id=m.sender_id
 WHERE NOT m.revoked AND to_tsvector('portuguese',coalesce(m.body,'')) @@ q.query
 AND (p_chat IS NULL OR coalesce(nullif(c.name,''),m.conversation_id)=p_chat)
 UNION ALL
 SELECT 'attachment'::text,m.session,m.message_id,coalesce(nullif(c.name,''),m.conversation_id),
 m.sent_at,coalesce(nullif(n.name,''),nullif(n.push_name,''),m.sender_id),
 a.attachment_id,a.filename,a.storage_path,a.extraction_method,
 ts_rank(to_tsvector('portuguese',coalesce(a.extracted_text,'')),q.query),
 ts_headline('portuguese',a.extracted_text,q.query,'MaxWords=35, MinWords=10, MaxFragments=2, StartSel=[, StopSel=]')
 FROM attachments a JOIN messages m USING(session,message_id) CROSS JOIN q
 LEFT JOIN chat_names c ON c.session=m.session AND c.chat_id=m.conversation_id
 LEFT JOIN contact_names n ON n.session=m.session AND n.contact_id=m.sender_id
 WHERE a.status='archived' AND a.extraction_status IN ('extracted','partial') AND NOT m.revoked
 AND to_tsvector('portuguese',coalesce(a.extracted_text,'')) @@ q.query
 AND (p_chat IS NULL OR coalesce(nullif(c.name,''),m.conversation_id)=p_chat)
)
SELECT * FROM hits ORDER BY score DESC,sent_at DESC LIMIT greatest(1,least(coalesce(p_limit,50),200));
$$;
COMMIT;
