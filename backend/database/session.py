from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from backend.core.config import settings

DATABASE_URL = settings.database_url

engine = create_engine(DATABASE_URL, future=True, pool_pre_ping=settings.database_type == "MySQL")


def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def run_lightweight_migrations() -> None:
    if settings.database_type != "SQLite":
        return

    def safe_add_column(conn, ddl: str) -> None:
        try:
            conn.execute(text(ddl))
        except OperationalError as exc:
            if "duplicate column name" not in str(exc).lower():
                raise

    with engine.begin() as conn:
        for table_name in ("dorms", "rooms", "people", "allocations", "stays", "vehicles"):
            table_exists = conn.execute(
                text("SELECT name FROM sqlite_master WHERE type='table' AND name=:table_name"),
                {"table_name": table_name},
            ).fetchone()
            if table_exists:
                columns = {
                    row[1]
                    for row in conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
                }
                if "created_at" not in columns:
                    safe_add_column(conn, f"ALTER TABLE {table_name} ADD COLUMN created_at DATETIME")
                    conn.execute(text(f"UPDATE {table_name} SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL"))
                if "updated_at" not in columns:
                    safe_add_column(conn, f"ALTER TABLE {table_name} ADD COLUMN updated_at DATETIME")
                    conn.execute(text(f"UPDATE {table_name} SET updated_at = CURRENT_TIMESTAMP WHERE updated_at IS NULL"))
                if "is_deleted" not in columns:
                    safe_add_column(conn, f"ALTER TABLE {table_name} ADD COLUMN is_deleted BOOLEAN DEFAULT 0 NOT NULL")

        room_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='rooms'")
        ).fetchone()
        if room_table_exists:
            room_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(rooms)")).fetchall()
            }
            if "bed_size" not in room_columns:
                safe_add_column(conn, "ALTER TABLE rooms ADD COLUMN bed_size VARCHAR(20)")
            if "light_type" not in room_columns:
                safe_add_column(conn, "ALTER TABLE rooms ADD COLUMN light_type VARCHAR(20)")
            if "light_count" not in room_columns:
                safe_add_column(conn, "ALTER TABLE rooms ADD COLUMN light_count INTEGER DEFAULT 0 NOT NULL")
            if "nightstand_count" not in room_columns:
                safe_add_column(conn, "ALTER TABLE rooms ADD COLUMN nightstand_count INTEGER DEFAULT 0 NOT NULL")
            if "trash_can_count" not in room_columns:
                safe_add_column(conn, "ALTER TABLE rooms ADD COLUMN trash_can_count INTEGER DEFAULT 0 NOT NULL")

        allocation_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='allocations'")
        ).fetchone()
        if allocation_table_exists:
            allocation_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(allocations)")).fetchall()
            }
            if "expected_check_out_date" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN expected_check_out_date DATE")
            if "actual_check_out_date" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN actual_check_out_date DATE")
            if "note" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN note VARCHAR(500)")
            if "hidden_from_user_history" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN hidden_from_user_history BOOLEAN DEFAULT 0 NOT NULL")
            if "temp_leave_start" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN temp_leave_start DATE")
            if "temp_leave_end" not in allocation_columns:
                safe_add_column(conn, "ALTER TABLE allocations ADD COLUMN temp_leave_end DATE")

        utility_bill_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='utility_bills'")
        ).fetchone()
        if utility_bill_table_exists:
            utility_bill_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(utility_bills)")).fetchall()
            }
            if "account" not in utility_bill_columns:
                safe_add_column(conn, "ALTER TABLE utility_bills ADD COLUMN account VARCHAR(200)")
            if "remind_enabled" not in utility_bill_columns:
                safe_add_column(conn, "ALTER TABLE utility_bills ADD COLUMN remind_enabled BOOLEAN DEFAULT 1 NOT NULL")

        users_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        ).fetchone()
        if users_table_exists:
            user_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()
            }
            if "receive_bill_reminders" not in user_columns:
                safe_add_column(conn, "ALTER TABLE users ADD COLUMN receive_bill_reminders BOOLEAN DEFAULT 0 NOT NULL")
            if "receive_vehicle_reminders" not in user_columns:
                safe_add_column(conn, "ALTER TABLE users ADD COLUMN receive_vehicle_reminders BOOLEAN DEFAULT 0 NOT NULL")
            if "can_manage_vehicles" not in user_columns:
                safe_add_column(conn, "ALTER TABLE users ADD COLUMN can_manage_vehicles BOOLEAN DEFAULT 0 NOT NULL")

        stay_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='stays'")
        ).fetchone()
        if stay_table_exists:
            stay_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(stays)")).fetchall()
            }
            if "actual_leave_date" not in stay_columns:
                safe_add_column(conn, "ALTER TABLE stays ADD COLUMN actual_leave_date DATE")
            if "note" not in stay_columns:
                safe_add_column(conn, "ALTER TABLE stays ADD COLUMN note VARCHAR(500)")

        vehicle_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='vehicles'")
        ).fetchone()
        if vehicle_table_exists:
            vehicle_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(vehicles)")).fetchall()
            }
            if "vehicle_type" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN vehicle_type VARCHAR(50)")
            if "base_dorm_id" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN base_dorm_id INTEGER")
            if "insurance_expire_date" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN insurance_expire_date DATE")
            if "inspection_expire_date" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN inspection_expire_date DATE")
            if "maintenance_due_date" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN maintenance_due_date DATE")
            if "note" not in vehicle_columns:
                safe_add_column(conn, "ALTER TABLE vehicles ADD COLUMN note VARCHAR(500)")
            # ---- 车辆管理 V2 新增字段 ----
            for ddl in (
                "ALTER TABLE vehicles ADD COLUMN vin VARCHAR(32)",
                "ALTER TABLE vehicles ADD COLUMN make VARCHAR(50)",
                "ALTER TABLE vehicles ADD COLUMN model VARCHAR(50)",
                "ALTER TABLE vehicles ADD COLUMN model_year INTEGER",
                "ALTER TABLE vehicles ADD COLUMN color VARCHAR(30)",
                "ALTER TABLE vehicles ADD COLUMN ownership_type VARCHAR(20) DEFAULT 'owned' NOT NULL",
                "ALTER TABLE vehicles ADD COLUMN purchase_date DATE",
                "ALTER TABLE vehicles ADD COLUMN purchase_price FLOAT",
                "ALTER TABLE vehicles ADD COLUMN lease_company VARCHAR(100)",
                "ALTER TABLE vehicles ADD COLUMN lease_start_date DATE",
                "ALTER TABLE vehicles ADD COLUMN lease_end_date DATE",
                "ALTER TABLE vehicles ADD COLUMN lease_monthly_fee FLOAT",
                "ALTER TABLE vehicles ADD COLUMN registration_expire_date DATE",
                "ALTER TABLE vehicles ADD COLUMN maintenance_due_mileage INTEGER",
                "ALTER TABLE vehicles ADD COLUMN odometer INTEGER",
                "ALTER TABLE vehicles ADD COLUMN odometer_updated_on DATE",
                "ALTER TABLE vehicles ADD COLUMN maintenance_interval_miles INTEGER",
                "ALTER TABLE vehicles ADD COLUMN maintenance_interval_months INTEGER",
            ):
                column_name = ddl.split("ADD COLUMN ")[1].split()[0]
                if column_name not in vehicle_columns:
                    safe_add_column(conn, ddl)
            # 旧状态值迁移到固定值域。
            conn.execute(text("UPDATE vehicles SET status = 'in_repair' WHERE status = 'maintenance'"))

        people_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='people'")
        ).fetchone()
        if people_table_exists:
            people_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(people)")).fetchall()
            }
            if "title" not in people_columns:
                safe_add_column(conn, "ALTER TABLE people ADD COLUMN title VARCHAR(50)")
            if "english_name" in people_columns:
                english_not_null = next(
                    row[3]
                    for row in conn.execute(text("PRAGMA table_info(people)")).fetchall()
                    if row[1] == "english_name"
                )
                if english_not_null:
                    conn.execute(text("PRAGMA foreign_keys=OFF"))
                    conn.execute(text("ALTER TABLE people RENAME TO people_legacy_nullable_english"))
                    conn.execute(
                        text(
                            """
                            CREATE TABLE people (
                                id INTEGER NOT NULL PRIMARY KEY,
                                chinese_name VARCHAR(50) NOT NULL,
                                english_name VARCHAR(50),
                                department VARCHAR(100) NOT NULL,
                                person_type VARCHAR(50) NOT NULL,
                                gender VARCHAR(10) NOT NULL,
                                created_at DATETIME,
                                updated_at DATETIME,
                                is_deleted BOOLEAN DEFAULT 0 NOT NULL
                            )
                            """
                        )
                    )
                    conn.execute(
                        text(
                            """
                            INSERT INTO people (
                                id, chinese_name, english_name, department, person_type, gender,
                                created_at, updated_at, is_deleted
                            )
                            SELECT
                                id, chinese_name, english_name, department, person_type, gender,
                                created_at, updated_at, is_deleted
                            FROM people_legacy_nullable_english
                            """
                        )
                    )
                    conn.execute(text("DROP TABLE people_legacy_nullable_english"))
                    conn.execute(text("PRAGMA foreign_keys=ON"))

        users_table_exists = conn.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        ).fetchone()
        if users_table_exists:
            user_columns = {
                row[1]
                for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()
            }
            if "dingtalk_userid" not in user_columns:
                safe_add_column(conn, "ALTER TABLE users ADD COLUMN dingtalk_userid VARCHAR(80)")
        if not users_table_exists:
            conn.execute(
                text(
                    """
                    CREATE TABLE users (
                        id INTEGER NOT NULL PRIMARY KEY,
                        username VARCHAR(80) NOT NULL UNIQUE,
                        password_hash VARCHAR(255) NOT NULL,
                        display_name VARCHAR(100),
                        role VARCHAR(40) NOT NULL DEFAULT 'user',
                        status VARCHAR(40) NOT NULL DEFAULT 'active',
                        last_login_at DATETIME,
                        created_at DATETIME,
                        updated_at DATETIME,
                        is_deleted BOOLEAN DEFAULT 0 NOT NULL
                    )
                    """
                )
            )
            conn.execute(text("CREATE INDEX ix_users_username ON users (username)"))
