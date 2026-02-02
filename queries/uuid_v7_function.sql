CREATE OR REPLACE FUNCTION public.uuid_generate_v7()
    RETURNS uuid
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
AS $BODY$
DECLARE
    unix_ts_ms bytea;
    uuid_bytes bytea;
    timestamp bigint;
BEGIN
    timestamp = floor(extract(epoch from clock_timestamp()) * 1000)::bigint;
    unix_ts_ms = substring(int8send(timestamp) from 3);
    uuid_bytes = gen_random_bytes(16);
    
    uuid_bytes = set_byte(uuid_bytes, 0, get_byte(unix_ts_ms, 1));
    uuid_bytes = set_byte(uuid_bytes, 1, get_byte(unix_ts_ms, 2));
    uuid_bytes = set_byte(uuid_bytes, 2, get_byte(unix_ts_ms, 3));
    uuid_bytes = set_byte(uuid_bytes, 3, get_byte(unix_ts_ms, 4));
    uuid_bytes = set_byte(uuid_bytes, 4, get_byte(unix_ts_ms, 5));
    uuid_bytes = set_byte(uuid_bytes, 5, get_byte(unix_ts_ms, 6));
    
    uuid_bytes = set_byte(uuid_bytes, 6, 
        (get_byte(uuid_bytes, 6) & x'0F'::int) | x'70'::int);
    
    uuid_bytes = set_byte(uuid_bytes, 8,
        (get_byte(uuid_bytes, 8) & x'3F'::int) | x'80'::int);
    
    RETURN encode(uuid_bytes, 'hex')::uuid;
END;
$BODY$;

ALTER FUNCTION public.uuid_generate_v7()
    OWNER TO postgres;
