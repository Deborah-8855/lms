<?php

use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

use App\Http\Controllers\SourceDocumentController;

Route::prefix('admin/ai')->group(function () {
    Route::get('documents', [SourceDocumentController::class, 'index'])->name('ai.docs.index');
    Route::get('documents/create', [SourceDocumentController::class, 'create'])->name('ai.docs.create');
    Route::post('documents', [SourceDocumentController::class, 'store'])->name('ai.docs.store');
    Route::get('documents/{doc}', [SourceDocumentController::class, 'show'])->name('ai.docs.show');
    Route::post('documents/{doc}/enqueue', [SourceDocumentController::class, 'enqueue'])->name('ai.docs.enqueue');
});

