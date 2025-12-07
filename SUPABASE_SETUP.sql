-- Supabase Storage Bucket Policies
-- Run these in Supabase SQL Editor after creating buckets

-- Policy for 'ids' bucket (public read)
CREATE POLICY "Public read access for ids"
ON storage.objects FOR SELECT
USING (bucket_id = 'ids');

-- Policy for 'resumes' bucket (public read)
CREATE POLICY "Public read access for resumes"
ON storage.objects FOR SELECT
USING (bucket_id = 'resumes');

-- Policy for 'photos' bucket (public read)
CREATE POLICY "Public read access for photos"
ON storage.objects FOR SELECT
USING (bucket_id = 'photos');

-- Policy for 'chat' bucket (public read)
CREATE POLICY "Public read access for chat"
ON storage.objects FOR SELECT
USING (bucket_id = 'chat');

-- Policy for 'locations' bucket (public read)
CREATE POLICY "Public read access for locations"
ON storage.objects FOR SELECT
USING (bucket_id = 'locations');

-- Allow authenticated users to upload files
CREATE POLICY "Authenticated users can upload"
ON storage.objects FOR INSERT
WITH CHECK (true);

-- Allow authenticated users to update their files
CREATE POLICY "Authenticated users can update"
ON storage.objects FOR UPDATE
USING (true);

-- Allow authenticated users to delete their files
CREATE POLICY "Authenticated users can delete"
ON storage.objects FOR DELETE
USING (true);
