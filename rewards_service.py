from flask import Flask, request, jsonify # type: ignore
import sqlite3
import os

app = Flask(__name__)
DB_FILE = "rewards.db"

def init_db():
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Rewards (
                UserID INTEGER PRIMARY KEY,
                Points INTEGER DEFAULT 0
            )
        """)
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error initializing database: {e}")

@app.route('/rewards/<int:user_id>', methods=['GET'])
def get_rewards(user_id):
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT Points FROM Rewards WHERE UserID = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        points = row[0] if row else 0
        return jsonify({"user_id": user_id, "points": points}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/rewards/add', methods=['POST'])
def add_rewards():
    data = request.json
    if not data or 'user_id' not in data or 'points' not in data:
        return jsonify({"error": "Missing user_id or points in request body"}), 400
        
    user_id = data['user_id']
    points_to_add = data['points']
    
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT Points FROM Rewards WHERE UserID = ?", (user_id,))
        row = cursor.fetchone()
        
        new_points = points_to_add
        if row:
            new_points += row[0]
            cursor.execute("UPDATE Rewards SET Points = ? WHERE UserID = ?", (new_points, user_id))
        else:
            cursor.execute("INSERT INTO Rewards (UserID, Points) VALUES (?, ?)", (user_id, new_points))
            
        conn.commit()
        conn.close()
        
        return jsonify({"user_id": user_id, "points": new_points, "message": "Points updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    # Run on port 5001
    app.run(host='127.0.0.1', port=5001, debug=True)
