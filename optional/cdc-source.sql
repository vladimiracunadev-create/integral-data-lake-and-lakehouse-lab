-- Entorno de PostgreSQL aislado, base de datos de aprendizaje exclusiva.
CREATE TABLE IF NOT EXISTS public.lab_cards(id text PRIMARY KEY, status text NOT NULL);
INSERT INTO public.lab_cards VALUES ('A','pending') ON CONFLICT DO NOTHING;
-- Ejecutar después de la captura inicial:
-- UPDATE public.lab_cards SET status='active' WHERE id='A';
-- INSERT INTO public.lab_cards VALUES ('B','active');
-- DELETE FROM public.lab_cards WHERE id='B';
