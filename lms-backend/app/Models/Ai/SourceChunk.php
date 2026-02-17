<?php

namespace App\Models\Ai;

use Illuminate\Database\Eloquent\Model;

class SourceChunk extends Model
{
    protected $table = 'ai.source_chunks';

    protected $fillable = [
        'source_document_id',
        'chunk_index',
        'heading',
        'page_start',
        'page_end',
        'text',
        'metadata',
    ];

    protected $casts = [
        'metadata' => 'array',
    ];

    public function document()
    {
        return $this->belongsTo(SourceDocument::class, 'source_document_id');
    }
}
