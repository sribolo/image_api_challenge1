import sqlite3

conn = sqlite3.connect("images.db", check_same_thread=False)
conn.row_factory = sqlite3.Row

conn.execute("""
CREATE TABLE IF NOT EXISTS images (
    id TEXT PRIMARY KEY,
    filename TEXT,
    status TEXT,
    format TEXT,
    width INTEGER,
    height INTEGER,
    filesize INTEGER,
    datetime TEXT,
    caption TEXT,
    error TEXT
)
""")
conn.commit()

def insert_image(id, filename):
    conn.execute("INSERT INTO images (id, filename, status) VALUES (?, ?, ?)",
                 (id, filename, "processing"))
    conn.commit()

def update_image(id, metadata, caption):
    conn.execute("""
        UPDATE images 
        SET status = ?, format = ?, width = ?, height = ?, filesize = ?, datetime = ?, caption = ?
        WHERE id = ?
    """, ("completed", *metadata, caption, id))
    conn.commit()

def mark_failed(id, error):
    conn.execute("UPDATE images SET status = ?, error = ? WHERE id = ?", ("failed", error, id))
    conn.commit()

def get_all_images():
    return conn.execute("SELECT * FROM images").fetchall()

def get_image_by_id(id):
    return conn.execute("SELECT * FROM images WHERE id = ?", (id,)).fetchone()

def get_stats():
    total = conn.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    completed = conn.execute("SELECT COUNT(*) FROM images WHERE status = 'completed'").fetchone()[0]
    failed = conn.execute("SELECT COUNT(*) FROM images WHERE status = 'failed'").fetchone()[0]
    processing = conn.execute("SELECT COUNT(*) FROM images WHERE status = 'processing'").fetchone()[0]
    
    # Calculate success rate
    success_rate = (completed / total * 100) if total > 0 else 0
    
    # Get average file size for completed images
    avg_size_result = conn.execute("SELECT AVG(filesize) FROM images WHERE status = 'completed'").fetchone()
    avg_file_size = avg_size_result[0] if avg_size_result[0] else 0
    
    return {
        "total": total,
        "completed": completed,
        "failed": failed,
        "processing": processing,
        "success_rate": round(success_rate, 2),
        "average_file_size_bytes": round(avg_file_size, 2)
    }
