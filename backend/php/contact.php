<?php
declare(strict_types=1);
require_once __DIR__ . '/config.php';
require_method('POST');
$data = request_data();
$name = trim((string)($data['name'] ?? ''));
$email = trim((string)($data['email'] ?? ''));
$subject = trim((string)($data['subject'] ?? ''));
$message = trim((string)($data['message'] ?? ''));

if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $subject === '' || $message === '') {
    json_response(['success' => false, 'message' => 'Please complete all fields with a valid email.'], 422);
}
try {
    $stmt = db()->prepare('INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)');
    $stmt->execute([$name, $email, $subject, $message]);
    json_response(['success' => true, 'message' => 'Your message has been saved.']);
} catch (Throwable $e) {
    error_log('GameVerse contact error: ' . $e->getMessage());
    json_response(['success' => false, 'message' => 'Could not save your message. Check the database connection and imported schema.'], 500);
}
