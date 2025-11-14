-- First, ensure the documents table has the correct structure
DO $$
BEGIN
    -- Create documents table if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM pg_tables WHERE schemaname = 'public' AND tablename = 'documents') THEN
        CREATE TABLE public.documents (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            employee_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
            doc_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_url TEXT NOT NULL,
            file_type TEXT,
            file_size BIGINT,
            expiry_date DATE,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        
        -- Create index for better query performance
        CREATE INDEX idx_documents_employee_id ON public.documents(employee_id);
        
        -- Enable RLS
        ALTER TABLE public.documents ENABLE ROW LEVEL SECURITY;
        
        -- Drop existing policies to avoid conflicts
        DROP POLICY IF EXISTS "Bypass RLS for service role" ON public.documents;
        DROP POLICY IF EXISTS "Users can delete their own documents" ON public.documents;
        DROP POLICY IF EXISTS "Users can insert their own documents" ON public.documents;
        DROP POLICY IF EXISTS "Users can update their own documents" ON public.documents;
        DROP POLICY IF EXISTS "Users can view their own documents" ON public.documents;
        
        -- Create policies
        -- 1. Bypass RLS for service role
        CREATE POLICY "Bypass RLS for service role" 
        ON public.documents
        FOR ALL
        USING (auth.role() = 'service_role')
        WITH CHECK (auth.role() = 'service_role');
        
        -- 2. Users can view their own documents
        CREATE POLICY "Users can view their own documents"
        ON public.documents
        FOR SELECT
        USING (auth.uid() = employee_id);
        
        -- 3. Users can insert their own documents
        CREATE POLICY "Users can insert their own documents"
        ON public.documents
        FOR INSERT
        WITH CHECK (auth.uid() = employee_id);
        
        -- 4. Users can update their own documents
        CREATE POLICY "Users can update their own documents"
        ON public.documents
        FOR UPDATE
        USING (auth.uid() = employee_id)
        WITH CHECK (auth.uid() = employee_id);
        
        -- 5. Users can delete their own documents
        CREATE POLICY "Users can delete their own documents"
        ON public.documents
        FOR DELETE
        USING (auth.uid() = employee_id);
        
        -- Add comments for documentation
        COMMENT ON TABLE public.documents IS 'Stores document metadata for employee documents';
        COMMENT ON COLUMN public.documents.employee_id IS 'Reference to the employee who owns this document';
        COMMENT ON COLUMN public.documents.file_path IS 'Path to the file in storage bucket';
        COMMENT ON COLUMN public.documents.file_url IS 'Public URL to access the document';
        COMMENT ON COLUMN public.documents.expiry_date IS 'Optional expiry date for the document';
        
        -- Notify that the table was created
        RAISE NOTICE 'Created documents table and set up RLS policies';
    ELSE
        RAISE NOTICE 'Documents table already exists';
    END IF;
EXCEPTION WHEN OTHERS THEN
    RAISE EXCEPTION 'Error setting up documents table: %', SQLERRM;
END $$;
