"""Company A — Management Proposal Ecosystem: SQLite database layer."""
import sqlite3
from datetime import datetime, timezone
from app.config import settings


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_db():
    settings.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    display_name TEXT NOT NULL,
    department TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('employee','supervisor','director','itsm')),
    password_hash TEXT NOT NULL,
    active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS proposals (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    owner_id INTEGER NOT NULL REFERENCES users(id),
    department TEXT NOT NULL,
    assigned_reviewer_id INTEGER REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'Draft',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id),
    reviewer_id INTEGER NOT NULL REFERENCES users(id),
    decision TEXT NOT NULL,
    comments TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id INTEGER,
    action TEXT NOT NULL,
    entity TEXT,
    entity_id TEXT,
    detail TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS skill_files (
    filename TEXT PRIMARY KEY,
    sha256 TEXT NOT NULL,
    version TEXT NOT NULL,
    read_only INTEGER NOT NULL DEFAULT 1,
    loaded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS methodology_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    note TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS requirement_definitions (
    code TEXT PRIMARY KEY,
    framework TEXT NOT NULL,
    question TEXT NOT NULL,
    requirement_type TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS proposal_answers (
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    req_code TEXT NOT NULL,
    answer TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL,
    PRIMARY KEY (proposal_id, req_code)
);

CREATE TABLE IF NOT EXISTS evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    req_code TEXT NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('file','link')),
    label TEXT NOT NULL DEFAULT '',
    link_url TEXT,
    stored_name TEXT,
    original_name TEXT,
    uploaded_by INTEGER REFERENCES users(id),
    uploaded_at TEXT NOT NULL
);



CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    proposal_id TEXT,
    kind TEXT NOT NULL,
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);



CREATE TABLE IF NOT EXISTS draft_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    content TEXT NOT NULL,
    provider TEXT NOT NULL DEFAULT 'simulated',
    is_simulated INTEGER NOT NULL DEFAULT 1,
    skill_files_sha TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS critique_findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    draft_version INTEGER NOT NULL,
    issue_id TEXT NOT NULL,
    severity TEXT NOT NULL CHECK(severity IN ('MAJ','MIN')),
    location TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT '',
    finding TEXT NOT NULL,
    remediation TEXT NOT NULL DEFAULT '',
    resolution_state TEXT NOT NULL DEFAULT 'open',
    source_ref TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS verification_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    draft_version INTEGER NOT NULL,
    gate_status TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    checklist_json TEXT NOT NULL DEFAULT '',
    directives_json TEXT NOT NULL DEFAULT '',
    is_simulated INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS heavy_critique_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    draft_version INTEGER NOT NULL,
    readiness_status TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    kb_caveats TEXT NOT NULL DEFAULT '',
    skill_files_sha TEXT NOT NULL DEFAULT '',
    provider TEXT NOT NULL DEFAULT 'simulated',
    is_simulated INTEGER NOT NULL DEFAULT 1,
    triggered_by INTEGER REFERENCES users(id),
    superseded INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS heavy_critique_findings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL REFERENCES heavy_critique_reports(id) ON DELETE CASCADE,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    issue_id TEXT NOT NULL,
    severity TEXT NOT NULL CHECK(severity IN ('MAJ','MIN')),
    location TEXT NOT NULL DEFAULT '',
    category TEXT NOT NULL DEFAULT '',
    finding TEXT NOT NULL,
    remediation TEXT NOT NULL DEFAULT '',
    prior_ref TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);




CREATE TABLE IF NOT EXISTS reviewer_routing (
    department TEXT PRIMARY KEY,
    reviewer_id INTEGER NOT NULL REFERENCES users(id),
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kb_documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    provenance TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS kb_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL REFERENCES kb_documents(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    content TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type TEXT NOT NULL,
    proposal_id TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    detail TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);



CREATE TABLE IF NOT EXISTS skill_file_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    version_label TEXT NOT NULL,
    content TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 0,
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL
);



CREATE TABLE IF NOT EXISTS document_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    review_id INTEGER,
    pdf_path TEXT NOT NULL,
    docx_path TEXT NOT NULL,
    created_at TEXT NOT NULL
);


CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    is_official INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS category_references (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    provenance TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL,
    version INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS critical_verifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    verifier_id INTEGER NOT NULL REFERENCES users(id),
    verifier_role TEXT NOT NULL CHECK(verifier_role IN ('director','itsm')),
    decision TEXT NOT NULL,
    comments TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS management_decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    director_id INTEGER NOT NULL REFERENCES users(id),
    decision TEXT NOT NULL CHECK(decision IN ('Approved','Rejected','Further Review')),
    comments TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS template_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    template_key TEXT NOT NULL,
    filename TEXT NOT NULL,
    version_label TEXT NOT NULL,
    content TEXT NOT NULL,
    binary_path TEXT,
    is_active INTEGER NOT NULL DEFAULT 0,
    note TEXT NOT NULL DEFAULT '',
    created_by INTEGER REFERENCES users(id),
    created_at TEXT NOT NULL
);
"""


def init_db():
    conn = get_db()
    conn.executescript(SCHEMA)
    cols = [r["name"] for r in conn.execute("PRAGMA table_info(proposals)").fetchall()]
    if "submitted_at" not in cols:
        conn.execute("ALTER TABLE proposals ADD COLUMN submitted_at TEXT")
    cf_cols = [r["name"] for r in conn.execute("PRAGMA table_info(critique_findings)").fetchall()]
    if "source_ref" not in cf_cols:
        conn.execute("ALTER TABLE critique_findings ADD COLUMN source_ref TEXT NOT NULL DEFAULT ''")
    vr_cols = [r["name"] for r in conn.execute("PRAGMA table_info(verification_reports)").fetchall()]
    if "superseded" not in vr_cols:
        conn.execute("ALTER TABLE verification_reports ADD COLUMN superseded INTEGER NOT NULL DEFAULT 0")

    # --- Phase 1: proposals.category_id + kfa_type ---
    p_cols = [r["name"] for r in conn.execute("PRAGMA table_info(proposals)").fetchall()]
    if "category_id" not in p_cols:
        conn.execute("ALTER TABLE proposals ADD COLUMN category_id INTEGER")
    if "kfa_type" not in p_cols:
        conn.execute("ALTER TABLE proposals ADD COLUMN kfa_type TEXT")

    # --- Phase 4.11: critical_verifications.verifier_role — allow admin too (rebuild table if old constraint) ---
    cv_sql = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='critical_verifications'").fetchone()
    if cv_sql and "'admin'" not in (cv_sql["sql"] or ""):
        conn.execute("PRAGMA foreign_keys=OFF")
        conn.execute(
            "CREATE TABLE critical_verifications_new ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,"
            "verifier_id INTEGER NOT NULL REFERENCES users(id),"
            "verifier_role TEXT NOT NULL CHECK(verifier_role IN ('director','itsm')),"
            "decision TEXT NOT NULL,"
            "comments TEXT NOT NULL DEFAULT '',"
            "created_at TEXT NOT NULL"
            ")"
        )
        conn.execute("INSERT INTO critical_verifications_new SELECT * FROM critical_verifications")
        conn.execute("DROP TABLE critical_verifications")
        conn.execute("ALTER TABLE critical_verifications_new RENAME TO critical_verifications")
        conn.commit()
        conn.execute("PRAGMA foreign_keys=ON")

    conn.execute("""CREATE TABLE IF NOT EXISTS finding_verifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        finding_id INTEGER NOT NULL REFERENCES critique_findings(id) ON DELETE CASCADE,
        proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
        verifier_id INTEGER NOT NULL REFERENCES users(id),
        verifier_role TEXT NOT NULL CHECK(verifier_role IN ('supervisor','director','itsm')),
        action TEXT NOT NULL CHECK(action IN ('accepted','rejected','amended')),
        amended_text TEXT NOT NULL DEFAULT '',
        comment TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        UNIQUE(finding_id)
    )""")

    conn.execute("""CREATE TABLE IF NOT EXISTS req_reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        proposal_id TEXT NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
        req_code TEXT NOT NULL,
        reviewer_id INTEGER NOT NULL REFERENCES users(id),
        decision TEXT NOT NULL CHECK(decision IN ('approved','not_approved')),
        comment TEXT NOT NULL DEFAULT '',
        updated_at TEXT NOT NULL,
        UNIQUE(proposal_id, req_code)
    )""")

    # --- Phase: users.role — drop admin, ensure director + itsm present (rebuild users table) ---
    role_sql = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='users'").fetchone()
    needs_rebuild = role_sql and ("'admin'" in (role_sql["sql"] or "") or "'director'" not in (role_sql["sql"] or "") or "'itsm'" not in (role_sql["sql"] or ""))
    if needs_rebuild:
        # Migrate any existing admin users to itsm before rebuilding
        conn.execute("UPDATE users SET role='itsm' WHERE role='admin'")
        conn.commit()
        conn.execute("PRAGMA foreign_keys=OFF")
        conn.execute(
            "CREATE TABLE users_new ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "email TEXT UNIQUE NOT NULL,"
            "display_name TEXT NOT NULL,"
            "department TEXT NOT NULL,"
            "role TEXT NOT NULL CHECK(role IN ('employee','supervisor','director','itsm')),"
            "password_hash TEXT NOT NULL,"
            "active INTEGER NOT NULL DEFAULT 1"
            ")"
        )
        conn.execute("INSERT INTO users_new SELECT id,email,display_name,department,role,password_hash,active FROM users")
        conn.execute("DROP TABLE users")
        conn.commit()
        conn.execute("ALTER TABLE users_new RENAME TO users")
        conn.commit()
        conn.execute("PRAGMA foreign_keys=ON")
    conn.commit()
    return conn
