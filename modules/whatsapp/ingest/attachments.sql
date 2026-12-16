BEGIN;
CREATE TABLE IF NOT EXISTS attachments (
    attachment_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    session text NOT NULL,
    message_id text NOT NULL,
    attachment_index integer NOT NULL DEFAULT 0 CHECK (attachment_index >= 0),
    filename text,
    mime_type text,
    storage_path text UNIQUE,
    size_bytes bigint CHECK (size_bytes >= 0),
    sha256 text CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','retry','archived','failed','skipped')),
    attempts integer NOT NULL DEFAULT 0,
    next_attempt_at timestamptz NOT NULL DEFAULT now(),
    downloaded_at timestamptz,
    last_error text,
    extracted_text text,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(session,message_id,attachment_index),
    FOREIGN KEY(session,message_id) REFERENCES messages(session,message_id)
);
CREATE INDEX IF NOT EXISTS attachments_pending_idx ON attachments(status,next_attempt_at);
CREATE INDEX IF NOT EXISTS attachments_sha256_idx ON attachments(sha256);
CREATE OR REPLACE VIEW vw_message_attachments AS
SELECT m.session,m.message_id,m.conversation_id,
       coalesce(nullif(c.name,''),m.conversation_id) AS chat_name,
       m.sender_id,coalesce(nullif(n.name,''),nullif(n.push_name,''),m.sender_id) AS sender_name,
       m.sent_at,m.body,m.has_media,m.media->>'url' AS waha_cache_url,
       a.attachment_id,coalesce(a.filename,m.media->>'filename') AS filename,
       coalesce(a.mime_type,m.media->>'mimetype') AS mime_type,a.storage_path,
       a.size_bytes,a.sha256,coalesce(a.status,'not_queued') AS status,
       a.attempts,a.downloaded_at,a.last_error,a.extracted_text
FROM messages m
LEFT JOIN attachments a ON a.session=m.session AND a.message_id=m.message_id
LEFT JOIN chat_names c ON c.session=m.session AND c.chat_id=m.conversation_id
LEFT JOIN contact_names n ON n.session=m.session AND n.contact_id=m.sender_id
WHERE m.has_media AND NOT m.revoked;
COMMIT;
