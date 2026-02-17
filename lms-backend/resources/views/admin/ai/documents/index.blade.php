<!doctype html>
<html>
<head><meta charset="utf-8"><title>AI Documents</title></head>
<body>
  <h1>AI Documents</h1>
  <p><a href="{{ route('ai.docs.create') }}">Upload new document</a></p>

  <table border="1" cellpadding="8">
    <thead>
      <tr>
        <th>ID</th>
        <th>Title</th>
        <th>Type</th>
        <th>Status</th>
        <th>Chunks</th>
        <th>Created</th>
      </tr>
    </thead>
    <tbody>
    @foreach($docs as $doc)
      <tr>
        <td>{{ $doc->id }}</td>
        <td><a href="{{ route('ai.docs.show', $doc->id) }}">{{ $doc->title }}</a></td>
        <td>{{ $doc->doc_type }}</td>
        <td>{{ $doc->status }}</td>
        <td>{{ $doc->chunks_count }}</td>
        <td>{{ $doc->created_at }}</td>
      </tr>
    @endforeach
    </tbody>
  </table>

  <div style="margin-top:12px;">
    {{ $docs->links() }}
  </div>
</body>
</html>
