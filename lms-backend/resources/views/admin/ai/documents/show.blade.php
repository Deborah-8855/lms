<!doctype html>
<html>
<head><meta charset="utf-8"><title>{{ $doc->title }}</title></head>
<body>
  <p><a href="{{ route('ai.docs.index') }}">← Back</a></p>

  <h1>{{ $doc->title }}</h1>

  @if(session('status'))
    <p style="color:green">{{ session('status') }}</p>
  @endif

  <ul>
    <li><b>ID:</b> {{ $doc->id }}</li>
    <li><b>Type:</b> {{ $doc->doc_type }}</li>
    <li><b>Status:</b> {{ $doc->status }}</li>
    <li><b>Status Message:</b> {{ $doc->status_message }}</li>
    <li><b>Chunks:</b> {{ $doc->chunks_count }}</li>
    <li><b>Bucket:</b> {{ $doc->bucket }}</li>
    <li><b>Storage path:</b> {{ $doc->storage_path }}</li>
    <li><b>Metadata:</b> <pre>{{ json_encode($doc->metadata, JSON_PRETTY_PRINT) }}</pre></li>
  </ul>

  <form method="POST" action="{{ route('ai.docs.enqueue', $doc->id) }}">
    @csrf
    <button type="submit">Send to ingestion queue</button>
  </form>
</body>
</html>
