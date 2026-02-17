<?php

namespace App\Http\Controllers;

use App\Http\Controllers\Controller;
use App\Models\Ai\SourceDocument;
use App\Services\Mq\RabbitMqPublisher;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;

class SourceDocumentController extends Controller
{
    public function index()
    {
        $docs = SourceDocument::query()
            ->withCount('chunks')
            ->orderByDesc('created_at')
            ->paginate(20);

        return view('admin.ai.documents.index', compact('docs'));
    }

    public function create()
    {
        return view('admin.ai.documents.create');
    }

    /**
     * Upload PDF -> store in MinIO -> create DB record.
     * IMPORTANT: storage_path MUST be a real key (not TEMP), otherwise ingestion worker will fail.
     */
    public function store(Request $request)
    {
        $data = $request->validate([
            'doc_type' => 'required|string|in:syllabus,textbook,past_paper,other',
            'title' => 'required|string|max:255',
            'language_code' => 'nullable|string|max:10',
            'published_year' => 'nullable|integer|min:1900|max:2100',

            'country_code' => 'nullable|string|max:10',
            'grade_level' => 'nullable|integer|min:1|max:20',
            'subject' => 'nullable|string|max:120',

            // allow large files (200MB)
            'file' => 'required|file|mimes:pdf|max:204800',
        ]);

        $file = $data['file'];
        $bucket = env('AWS_BUCKET', 'lms-content');

        // 1) Create DB record first so we get an auto-increment ID
        $doc = SourceDocument::create([
            'doc_type' => $data['doc_type'],
            'title' => $data['title'],
            'language_code' => $data['language_code'] ?? null,
            'published_year' => $data['published_year'] ?? null,

            'storage_disk' => 's3',
            'bucket' => $bucket,
            'storage_path' => 'TEMP', // will be updated after upload
            'original_file_name' => $file->getClientOriginalName(),

            'status' => 'pending',
            'status_message' => null,

            'metadata' => [
                'country_code' => $data['country_code'] ?? null,
                'grade_level' => $data['grade_level'] ?? null,
                'subject' => $data['subject'] ?? null,
            ],
        ]);

        // 2) Upload PDF to MinIO/S3 (streamed)
        $dir = "ai-docs/{$doc->id}";
        $filename = $file->getClientOriginalName();

        try {
            // ✅ stream upload; do NOT use file_get_contents
            Storage::disk('s3')->putFileAs($dir, $file, $filename);

            // 3) Update storage_path only if upload succeeded
            $doc->update([
                'storage_path' => "{$dir}/{$filename}",
                'status' => 'pending',
                'status_message' => 'Uploaded successfully. Ready for ingestion.',
            ]);
        } catch (\Throwable $e) {
            // Mark as failed so dev can see why
            $doc->update([
                'status' => 'failed',
                'status_message' => 'Upload to MinIO failed: ' . $e->getMessage(),
            ]);

            return redirect()
                ->route('ai.docs.show', ['doc' => $doc->id])
                ->with('status', 'Upload failed: ' . $e->getMessage());
        }

        return redirect()
            ->route('ai.docs.show', ['doc' => $doc->id])
            ->with('status', 'Uploaded successfully. Now click "Send to ingestion queue".');
    }

    public function show(SourceDocument $doc)
    {
        $doc->loadCount('chunks');
        return view('admin.ai.documents.show', compact('doc'));
    }

    /**
     * Enqueue ingestion job (must be fast).
     * We BLOCK enqueue if storage_path is TEMP because worker will 404.
     */
    public function enqueue(SourceDocument $doc, RabbitMqPublisher $publisher)
    {
        // ✅ Block broken jobs early
        if (!$doc->storage_path || $doc->storage_path === 'TEMP') {
            $doc->update([
                'status' => 'failed',
                'status_message' => 'Cannot enqueue: storage_path is TEMP (file not uploaded to MinIO). Re-upload the document.',
            ]);

            return redirect()
                ->route('ai.docs.show', ['doc' => $doc->id])
                ->with('status', 'Cannot enqueue: storage_path is TEMP. Re-upload the document.');
        }

        $doc->update([
            'status' => 'queued',
            'status_message' => 'Queued for ingestion',
        ]);

        try {
            $publisher->publish('ingest_pdf', [
                'doc_id' => $doc->id,
                'storage_disk' => $doc->storage_disk,
                'bucket' => $doc->bucket,
                'storage_path' => $doc->storage_path,
                'doc_type' => $doc->doc_type,
                'metadata' => $doc->metadata ?? [],
            ]);
        } catch (\Throwable $e) {
            $doc->update([
                'status' => 'failed',
                'status_message' => 'RabbitMQ publish failed: ' . $e->getMessage(),
            ]);

            return redirect()
                ->route('ai.docs.show', ['doc' => $doc->id])
                ->with('status', 'Failed to enqueue job: ' . $e->getMessage());
        }

        return redirect()
            ->route('ai.docs.show', ['doc' => $doc->id])
            ->with('status', 'Ingestion job published to RabbitMQ.');
    }
}