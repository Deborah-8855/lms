<?php

namespace App\Models\Ai;

use Illuminate\Database\Eloquent\Model;

class SourceDocument extends Model
{
    protected $table = 'ai.source_documents';

    protected $fillable = [
        'tenant_id',
        'institution_id',
        'doc_type',
        'title',
        'language_code',
        'published_year',
        'storage_disk',
        'bucket',
        'storage_path',
        'original_file_name',
        'status',
        'status_message',
        'metadata',
    ];

    protected $casts = [
        'metadata' => 'array',
    ];

    public function chunks()
    {
        return $this->hasMany(SourceChunk::class, 'source_document_id');
    }
}
