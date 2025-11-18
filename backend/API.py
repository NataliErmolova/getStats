from flask import Flask, request, json, jsonify
from flask_cors import CORS
import psycopg2
from psycopg2 import OperationalError
import redis
import json as pyjson

app = Flask(__name__)

CORS(app, origins=['http://localhost:3000'])

with open("config.json") as data:
    jsonData = json.load(data)
    db = jsonData["db"]
    r = redis.Redis.from_url(jsonData.get("redis_url"), decode_responses=True)

    #lru
    r.config_set("maxmemory", "256mb")
    r.config_set("maxmemory-policy", "allkeys-lru")

def get_connection():
    return psycopg2.connect(
        dbname = db["database"],
        user = db["user"],
        password = db["password"],
        host = db["host"],
        port = db["port"]
    )


#cache time to live in seconds
PRIMARY_TTL = 30
STALE_TTL = 60 * 60 #an hour


def _set_cache(key, value):
    try:
        r.setex(key, PRIMARY_TTL, pyjson.dumps(value))
        #stale copy with longer lifetime
        r.setex(f"{key}:stale", STALE_TTL, pyjson.dumps(value))
    except Exception:
        pass


def _get_stale(key):
    try:
        v = r.get(f"{key}:stale")
        if v:
            return pyjson.loads(v)
    except Exception:
        pass
    return None


@app.route('/stats/<int:id>', methods=['PUT'])
def update_stat(id):
    data = request.get_json()
    required = ("name", "height", "weight", "age", "version")

    #validate request
    if not all(k in data for k in required):
        return {"error": f"missing fields, need {required}"}, 400
    
    conn = None
    cursor = None

    try:
        # mark the version as "updating"
        try:
            r.setex("stats:updating", 60, "1")
        except Exception:
            pass

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, height, weight, age, version
            FROM public.update_stat(%s,%s,%s,%s,%s,%s);
        """, (id, data["name"], data["height"], data["weight"], data["age"], data["version"]))

        row = cursor.fetchone()
        conn.commit()

        # version mismatch, so update is in progress
        if not row:
            return {"error": "update is in progress, try again later"}, 409
        
        updated = {
            "id": row[0],
            "name": row[1],
            "height": row[2],
            "weight": row[3],
            "age": row[4],
            "version": row[5],
        }

        # sync db with cache 
        _set_cache(f"stats:{id}:v1", updated)

        return jsonify(updated), 200
        
    except Exception as e:
        if conn:
            conn.rollback()
        return {"Error": str(e)}, 500
    finally:
        if conn:
            conn.close()
        if cursor:
            cursor.close()

        # clear global updating flag
        try:
            r.delete("stats:updating")
        except Exception:
            pass

@app.route("/stats", methods=['GET'])
def stats():
    #return cached
    CACHE_KEY = "stats:v1"
    cached = r.get(CACHE_KEY)
    if cached:
        return jsonify(json.loads(cached))
    
    # if DB is being updated return stale list
    try:
        if r.get("stats:updating"):
            stale = _get_stale(CACHE_KEY)
            if stale:
                return jsonify(stale)
    except Exception:
        pass


    #return db data
    conn = None
    cursor = None

    try:
        try:
            conn = get_connection()
            
            if(conn == None):
                return {"Error": "Database Error"} 
        except OperationalError as e:
            return {"Error": "Database Error"}
        
        cursor = conn.cursor()
        
        query = 'SELECT * FROM public.get_stats()'
        cursor.execute(query)

        response = cursor.fetchall()

        stats = [{
            "id": row[0],
            "name": row[1],
            "height": row[2],
            "weight": row[3],
            "age": row[4]
        } for row in response]

        # sync cache with db (primary + stale copy)
        _set_cache(CACHE_KEY, stats)

        conn.commit()

        return jsonify(stats)
    
    except Exception as e:
        if conn:
            conn.rollback()
        # return stale list if DB has an error
        stale = _get_stale(CACHE_KEY)
        if stale:
            return jsonify(stale)
        return {"Error": str(e)}, 500
    
    finally:
        if conn:
            conn.close()
        if cursor:
            cursor.close()



if __name__ == "__main__":
    app.run(debug=True)