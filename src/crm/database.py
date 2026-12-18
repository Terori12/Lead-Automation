
import sqlite3


# STEP 1: Database connection

def get_connection():
    conn = sqlite3.connect(
        "leads.db",
        timeout=30
    )

    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")

    return conn


# STEP 2: Create tables

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (

            lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_key TEXT UNIQUE,
            name TEXT,
            email TEXT,
            phone TEXT,
            source TEXT,
            need TEXT,
            budget_amount REAL,
            currency TEXT,
            timeline TEXT,
            decision_maker INTEGER,
            score TEXT,
            reason TEXT,
            confidence REAL,
            status TEXT,
            owner TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lead_activities (

            activity_id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            activity_type TEXT,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (lead_id)
            REFERENCES leads(lead_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS processed_events (

            event_id TEXT PRIMARY KEY,
            lead_id INTEGER,
            status TEXT,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (lead_id)
            REFERENCES leads(lead_id)
        )
    """)

    # Add new columns to existing databases
    cursor.execute("PRAGMA table_info(leads)")

    existing_columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "company" not in existing_columns:
        cursor.execute(
            "ALTER TABLE leads ADD COLUMN company TEXT"
        )

    if "location" not in existing_columns:
        cursor.execute(
            "ALTER TABLE leads ADD COLUMN location TEXT"
        )
        # Store customer communication preferences
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_preferences (
            customer_key TEXT PRIMARY KEY,
            opted_out INTEGER DEFAULT 1,
            reason TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Store requests that need human attention
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS human_handover_queue (
            handover_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT UNIQUE,
            customer_key TEXT,
            reason TEXT,
            customer_message TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (event_id) REFERENCES processed_events(event_id)
        )
    """)

    # Maintain a record of safety-related events
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS safety_events (
            safety_event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id TEXT,
            customer_key TEXT,
            intent TEXT,
            route TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (event_id) REFERENCES processed_events(event_id)
        )
    """)

    conn.commit()
    conn.close()


# STEP 3: Insert lead

def insert_lead(lead_key, name, email, phone, source):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR IGNORE INTO leads
            (lead_key, name, email, phone, source, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            lead_key,
            name,
            email,
            phone,
            source,
            "New"
        ))

        result = cursor.execute("""
            SELECT lead_id
            FROM leads
            WHERE lead_key = ?
        """, (lead_key,)).fetchone()

        conn.commit()

        return result[0]

    except sqlite3.Error:
        conn.rollback()
        raise

    finally:
        conn.close()

# STEP 4: Find existing lead using email or phone

def find_existing_lead(email=None, phone=None):

    email = email.strip().lower() if email else None
    phone = phone.strip() if phone else None

    if not email and not phone:
        return None

    conn = get_connection()
    cursor = conn.cursor()

    conditions = []
    values = []

    if email:
        conditions.append("LOWER(email) = ?")
        values.append(email)

    if phone:
        conditions.append("phone = ?")
        values.append(phone)

    query = f"""
        SELECT lead_id
        FROM leads
        WHERE {" OR ".join(conditions)}
        LIMIT 1
    """

    cursor.execute(query, values)

    result = cursor.fetchone()

    conn.close()

    return result[0] if result else None


# STEP 5: Store activity history

def add_activity(lead_id, activity_type, description):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO lead_activities
        (lead_id, activity_type, description)

        VALUES (?, ?, ?)
    """, (
        lead_id,
        activity_type,
        description
    ))

    conn.commit()
    conn.close()


# STEP 6: Update lead qualification details

def update_lead_qualification(
    lead_id,
    qualification,
    score_result,
    confidence,
    status
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE leads
        SET
            need = ?,
            budget_amount = ?,
            currency = ?,
            timeline = ?,
            decision_maker = ?,
            company = ?,
            location = ?,
            score = ?,
            reason = ?,
            confidence = ?,
            status = ?
        WHERE lead_id = ?
    """, (
        qualification.need,
        qualification.budget_amount,
        qualification.currency,
        qualification.timeline,
        (
            int(qualification.decision_maker)
            if qualification.decision_maker is not None
            else None
        ),
        qualification.company,
        qualification.location,
        str(score_result["score"]),
        ", ".join(score_result["signals"]),
        confidence,
        status,
        lead_id
    ))

    conn.commit()
    conn.close()


# STEP 7: Claim a webhook event

def claim_event(event_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("""
            INSERT OR IGNORE INTO processed_events
            (event_id, status)
            VALUES (?, 'processing')
        """, (event_id,))

        if cursor.rowcount == 1:

            conn.commit()
            return True

        cursor.execute("""
            UPDATE processed_events
            SET status = 'processing',
                processed_at = CURRENT_TIMESTAMP
            WHERE event_id = ?
            AND status = 'failed'
        """, (event_id,))

        claimed = cursor.rowcount == 1

        conn.commit()

        return claimed

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# STEP 8: Update webhook event status

def finish_event(event_id, lead_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE processed_events
        SET lead_id = ?,
            status = ?,
            processed_at = CURRENT_TIMESTAMP
        WHERE event_id = ?
    """, (
        lead_id,
        status,
        event_id
    ))

    conn.commit()
    conn.close()
def set_contact_opt_out(customer_key, reason):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO contact_preferences
        (customer_key, opted_out, reason)
        VALUES (?, 1, ?)
        ON CONFLICT(customer_key)
        DO UPDATE SET
            opted_out = 1,
            reason = excluded.reason,
            updated_at = CURRENT_TIMESTAMP
    """, (customer_key, reason))

    conn.commit()
    conn.close()
def is_contact_opted_out(customer_key):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT opted_out
        FROM contact_preferences
        WHERE customer_key = ?
    """, (customer_key,))

    result = cursor.fetchone()
    conn.close()

    return bool(result[0]) if result else False

def create_handover_request(
    event_id, customer_key, reason, customer_message
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO human_handover_queue
        (event_id, customer_key, reason, customer_message)
        VALUES (?, ?, ?, ?)
    """, (event_id, customer_key, reason, customer_message))

    conn.commit()
    conn.close()
def record_safety_event(
    event_id, customer_key, intent, route, details
):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO safety_events
        (event_id, customer_key, intent, route, details)
        VALUES (?, ?, ?, ?, ?)
    """, (event_id, customer_key, intent, route, details))

    conn.commit()
    conn.close()
def get_handover_requests():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT handover_id, event_id, customer_key,
               reason, customer_message, status
        FROM human_handover_queue
    """)

    results = cursor.fetchall()
    conn.close()

    return results

def get_safety_events():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT safety_event_id, event_id, customer_key,
               intent, route, details
        FROM safety_events
    """)

    results = cursor.fetchall()
    conn.close()

    return results

