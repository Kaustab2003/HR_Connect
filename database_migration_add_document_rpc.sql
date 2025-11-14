-- Create or replace the add_document function with SECURITY DEFINER
CREATE OR REPLACE FUNCTION public.add_document(
    p_employee_id UUID,
    p_doc_name TEXT,
    p_file_path TEXT,
    p_file_url TEXT,
    p_expiry_date DATE DEFAULT NULL
) 
RETURNS JSONB
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
    result JSONB;
BEGIN
    -- Insert the document record
    INSERT INTO documents (
        employee_id,
        doc_name,
        file_path,
        file_url,
        expiry_date,
        uploaded_at
    ) VALUES (
        p_employee_id,
        p_doc_name,
        p_file_path,
        p_file_url,
        p_expiry_date,
        NOW()
    )
    RETURNING to_jsonb(documents.*) INTO result;
    
    RETURN jsonb_build_object('success', true, 'data', result);
    
EXCEPTION WHEN OTHERS THEN
    RETURN jsonb_build_object(
        'success', false,
        'error', SQLERRM,
        'detail', SQLSTATE
    );
END;
$$;

-- Grant execute permission to authenticated users
GRANT EXECUTE ON FUNCTION public.add_document(UUID, TEXT, TEXT, TEXT, DATE) TO authenticated;

-- Create or update RLS policies on documents table
DO $$
BEGIN
    -- Enable RLS if not already enabled
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE tablename = 'documents' 
        AND schemaname = 'public'
    ) THEN
        -- Enable RLS on documents table
        ALTER TABLE public.documents ENABLE ROW LEVEL SECURITY;
        
        -- Policy to allow users to see their own documents
        CREATE POLICY "Users can view their own documents"
        ON public.documents
        FOR SELECT
        USING (auth.uid() = employee_id);
        
        -- Policy to allow users to insert their own documents
        CREATE POLICY "Users can insert their own documents"
        ON public.documents
        FOR INSERT
        WITH CHECK (auth.uid() = employee_id);
        
        -- Policy to allow users to update their own documents
        CREATE POLICY "Users can update their own documents"
        ON public.documents
        FOR UPDATE
        USING (auth.uid() = employee_id);
        
        -- Policy to allow users to delete their own documents
        CREATE POLICY "Users can delete their own documents"
        ON public.documents
        FOR DELETE
        USING (auth.uid() = employee_id);
    END IF;
END
$$;
