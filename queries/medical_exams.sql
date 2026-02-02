CREATE TABLE IF NOT EXISTS public.medical_exams
(
    id uuid NOT NULL DEFAULT uuid_generate_v7(),
    organization_id uuid NOT NULL,
    patient_id uuid,
    exam_type character varying(100) COLLATE pg_catalog."default",
    status character varying(50) COLLATE pg_catalog."default" NOT NULL DEFAULT 'pending'::character varying,
    requested_at timestamp with time zone,
    notes text COLLATE pg_catalog."default",
    created_at timestamp with time zone DEFAULT now(),
    updated_at timestamp with time zone DEFAULT now(),
    deleted_at timestamp with time zone,
    CONSTRAINT medical_exams_pkey PRIMARY KEY (id),
    CONSTRAINT fk_medical_exams_organization FOREIGN KEY (organization_id)
        REFERENCES public.organizations (id),
    CONSTRAINT fk_medical_exams_patient FOREIGN KEY (patient_id)
        REFERENCES public.patients (id) MATCH SIMPLE
        ON UPDATE CASCADE
        ON DELETE SET NULL
)
TABLESPACE pg_default;


ALTER TABLE public.medical_exams
    OWNER TO postgres;


CREATE INDEX IF NOT EXISTS idx_medical_exams_organization_id
    ON public.medical_exams USING btree
    (organization_id)
    TABLESPACE pg_default;

CREATE INDEX IF NOT EXISTS idx_medical_exams_status
    ON public.medical_exams USING btree
    (status)
    TABLESPACE pg_default;

CREATE INDEX IF NOT EXISTS idx_medical_exams_deleted_at
    ON public.medical_exams USING btree
    (deleted_at ASC NULLS LAST)
    TABLESPACE pg_default;


CREATE OR REPLACE FUNCTION public.update_medical_exams_updated_at()
    RETURNS trigger
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE NOT LEAKPROOF
AS $BODY$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$BODY$;

ALTER FUNCTION public.update_medical_exams_updated_at()
    OWNER TO postgres;


DROP TRIGGER IF EXISTS trigger_update_medical_exams_updated_at ON public.medical_exams;

CREATE TRIGGER trigger_update_medical_exams_updated_at
    BEFORE UPDATE 
    ON public.medical_exams
    FOR EACH ROW
    EXECUTE FUNCTION public.update_medical_exams_updated_at();