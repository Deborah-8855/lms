<!doctype html>
<html>
<head><meta charset="utf-8"><title>Upload AI Document</title></head>
<body>
  <h1>Upload AI Document (PDF)</h1>

  <form method="POST" action="{{ route('ai.docs.store') }}" enctype="multipart/form-data">
    @csrf

    <p>
      <label>Document Type</label><br>
      <select name="doc_type">
        <option value="syllabus">Syllabus</option>
        <option value="textbook">Textbook</option>
        <option value="past_paper">Past Paper</option>
        <option value="other">Other</option>
      </select>
    </p>

    <p>
      <label>Title</label><br>
      <input name="title" style="width:420px" required>
    </p>

    <p>
      <label>Language (optional)</label><br>
      <input name="language_code" placeholder="en" style="width:120px">
    </p>

    <p>
      <label>Published Year (optional)</label><br>
      <input name="published_year" type="number" placeholder="2023" style="width:120px">
    </p>

    <hr>

    <p>
      <label>Country Code (optional)</label><br>
      <input name="country_code" placeholder="ET" style="width:120px">
    </p>

    <p>
      <label>Grade Level (optional)</label><br>
      <input name="grade_level" type="number" placeholder="9" style="width:120px">
    </p>

    <p>
      <label>Subject (optional)</label><br>
      <input name="subject" placeholder="Chemistry" style="width:240px">
    </p>

    <hr>

    <p>
      <label>PDF File</label><br>
      <input type="file" name="file" accept="application/pdf" required>
    </p>

    <button type="submit">Upload</button>
    <a href="{{ route('ai.docs.index') }}">Cancel</a>
  </form>

  @if($errors->any())
    <div style="color:red; margin-top:10px;">
      <ul>
        @foreach($errors->all() as $e)
          <li>{{ $e }}</li>
        @endforeach
      </ul>
    </div>
  @endif
</body>
</html>
