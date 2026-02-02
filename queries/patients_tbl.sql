CREATE TABLE IF NOT EXISTS public.patients
(
    id uuid NOT NULL DEFAULT uuid_generate_v7(),
    created_at timestamp with time zone,
    updated_at timestamp with time zone,
    deleted_at timestamp with time zone,
    organization_id uuid NOT NULL,
    cpf text COLLATE pg_catalog."default",
    ssn text COLLATE pg_catalog."default",
    name text COLLATE pg_catalog."default",
    dob timestamp with time zone,
    gender text COLLATE pg_catalog."default",
    address text COLLATE pg_catalog."default",
    contact text COLLATE pg_catalog."default",
    CONSTRAINT patients_pkey PRIMARY KEY (id),
    CONSTRAINT uni_patients_cpf UNIQUE (cpf),
    CONSTRAINT uni_patients_ssn UNIQUE (ssn),
    CONSTRAINT fk_patients_organization FOREIGN KEY (organization_id)
        REFERENCES public.organizations (id) MATCH SIMPLE
        ON UPDATE CASCADE
        ON DELETE SET NULL
)

TABLESPACE pg_default;

ALTER TABLE public.patients
    OWNER to postgres;


CREATE INDEX IF NOT EXISTS idx_patients_deleted_at
    ON public.patients USING btree
    (deleted_at ASC NULLS LAST)
    TABLESPACE pg_default;

CREATE INDEX IF NOT EXISTS idx_patients_organization_id
    ON public.patients USING btree
    (organization_id ASC NULLS LAST)
    TABLESPACE pg_default;