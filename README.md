# getStats

## Prerequisites

**_Node.js (v14 or higher)_**

**_Python 3.8 or higher_**

**_PostgreSQL 12 or higher_**

**_Redis 6.0 or higher_**

## Database Setup
**1.** Create the Sequence for **id** Generation
```
CREATE SEQUENCE IF NOT EXISTS public.stats_id_seq
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 2147483647
    CACHE 1;
```
**2.** Create the Stats Table

```
CREATE TABLE IF NOT EXISTS public.stats
(
    id integer NOT NULL DEFAULT nextval('stats_id_seq'::regclass),
    name character varying(255) COLLATE pg_catalog."default" NOT NULL,
    height double precision NOT NULL,
    weight double precision NOT NULL,
    age integer NOT NULL,
    CONSTRAINT stats_pkey PRIMARY KEY (id)
);

```  

**3.** Create the get_stats Function
```
CREATE OR REPLACE FUNCTION public.get_stats()
    RETURNS TABLE(id integer, name character varying, height double precision, weight double precision, age integer) 
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
    ROWS 1000
	AS $$

BEGIN
    RETURN QUERY
    SELECT s.id, s.name, s.height, s.weight, s.age
    FROM stats s;
END;
$$s

```
**4.** Create the update_stats function
```
CREATE OR REPLACE FUNCTION public.update_stat(
	p_id integer,
	p_name character varying,
	p_height double precision,
	p_weight double precision,
	p_age integer,
	p_version integer)
    RETURNS TABLE(id integer, name character varying, height double precision, weight double precision, age integer, version integer) 
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
    ROWS 1000

AS $$
BEGIN
    UPDATE public.stats
    SET
        name = p_name,
        height = p_height,
        weight = p_weight,
        age = p_age,
        version = version + 1 
    WHERE id = p_id
      AND version = p_version
    RETURNING stats.id, stats.name, stats.height, stats.weight, stats.age, stats.version
    INTO STRICT id, name, height, weight, age, version;

    RETURN NEXT;

END;
$$;
```

## Redis Setup with docker
**1.** Pull Redis image
```
docker pull redis:latest
```

**2.** Run Redis container
```
docker run -d --name redis-cache -p 6379:6379 redis:latest
```

**3.** Verify that Redis is running
```
docker ps
```
>You should see the redis-cache container running on port 6379.
## Backend Setup
**1.** Install Dependencies
```
cd backend
pip install -r requirements.txt
```
**2.** Configure Database Connection
Create a **config.json** file in the backend directory:
```
{
  "db": {
    "database": "your_database_name",
    "user": "postgres",
    "password": "your_password",
    "host": "localhost",
    "port": 5432
  },
  "redis_url": "redis://localhost:6379"
}
```
**3.** Run the Flask Application
```
python API.py
```

## Frontend Setup
**1.** Install Dependencies
```

cd frontend
npm install
```
**2.** Start the Development Server
```
npm start
```

