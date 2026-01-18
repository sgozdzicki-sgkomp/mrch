from flask import Flask, jsonify
import mysql.connector
import os
import sys

app = Flask(__name__)

def check_replication():
    """Check MariaDB replication status"""
    try:
        conn = mysql.connector.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', '3306')),
            user=os.getenv('DB_USER', 'repl_monitor'),
            password=os.getenv('DB_PASSWORD', ''),
            connect_timeout=5
        )

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SHOW SLAVE STATUS")
        status = cursor.fetchone()

        cursor.close()
        conn.close()

        if not status:
            return False, "Not configured as replica"

        io_running = status.get('Slave_IO_Running', 'No')
        sql_running = status.get('Slave_SQL_Running', 'No')
        seconds_behind = status.get('Seconds_Behind_Master')

        if io_running == 'Yes' and sql_running == 'Yes':
            if seconds_behind is not None:
                return True, f"Replication OK (lag: {seconds_behind}s)"
            return True, "Replication OK"

        return False, f"IO: {io_running}, SQL: {sql_running}"

    except mysql.connector.Error as e:
        return False, f"Database error: {str(e)}"
    except Exception as e:
        return False, f"Error: {str(e)}"

@app.route('/health')
@app.route('/')
def health():
    """Health check endpoint"""
    is_healthy, message = check_replication()

    if is_healthy:
        return jsonify({
            'status': 'healthy',
            'message': message
        }), 200
    else:
        return jsonify({
            'status': 'unhealthy',
            'message': message
        }), 500

if __name__ == '__main__':
    # Validate required environment variables
    required_vars = ['DB_HOST', 'DB_USER', 'DB_PASSWORD']
    missing = [v for v in required_vars if not os.getenv(v)]

    if missing:
        print(f"Error: Missing required environment variables: {', '.join(missing)}")
        sys.exit(1)

    app.run(host='0.0.0.0', port=8080)