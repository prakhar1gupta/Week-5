from flask import Flask, request, jsonify
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config["MONGO_URI"] = "mongodb://localhost:27017/userdb"

mongo = PyMongo(app)
users = mongo.db.users

@app.route('/users', methods=['GET'])
def get_users():
    all_users = users.find()
    result = []
    for user in all_users:
        result.append({
            "id": str(user["_id"]),
            "name": user["name"],
            "email": user["email"]
        })
    return jsonify(result)

@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if "email" not in data or not data["email"]:
        return jsonify({"error": "Email is required"}), 400
    if "password" not in data or len(data["password"]) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    hashed_password = generate_password_hash(data["password"])
    user_id = users.insert_one({
        "name": data.get("name", ""),
        "email": data["email"],
        "password": hashed_password
    }).inserted_id
    return jsonify({"id": str(user_id)}), 201

@app.route('/users/<user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.get_json()
    update_fields = {}
    if "name" in data:
        update_fields["name"] = data["name"]
    if "email" in data:
        update_fields["email"] = data["email"]
    if "password" in data:
        if len(data["password"]) < 6:
            return jsonify({"error": "Password must be at least 6 characters"}), 400
        update_fields["password"] = generate_password_hash(data["password"])
    users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_fields}
    )
    return jsonify({"msg": "User updated"})

@app.route('/users/<user_id>', methods=['PATCH'])
def patch_user(user_id):
    try:
        data = request.get_json()
        update_fields = {}
        if "name" in data:
            update_fields["name"] = data["name"]
        if "email" in data:
            update_fields["email"] = data["email"]
        if "password" in data:
            if len(data["password"]) < 6:
                return jsonify({"error": "Password must be at least 6 characters"}), 400
            update_fields["password"] = generate_password_hash(data["password"])
        if not update_fields:
            return jsonify({"error": "No valid fields to update"}), 400
        result = users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_fields}
        )
        if result.matched_count == 0:
            return jsonify({"error": "User not found"}), 404
        return jsonify({"msg": "User partially updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/users/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        result = users.delete_one({"_id": ObjectId(user_id)})
        if result.deleted_count == 1:
            return jsonify({"msg": "User deleted"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
