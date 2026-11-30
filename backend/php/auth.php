<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/config.php';

$action = $_GET['action'] ?? '';
$data = request_data();

if ($action === 'register') {
    require_method('POST');
    $name = trim((string)($data['name'] ?? ''));
    $email = strtolower(trim((string)($data['email'] ?? '')));
    $password = (string)($data['password'] ?? '');

    if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($password) < 8) {
        json_response(['success' => false, 'message' => 'Enter a name, valid email and password of at least 8 characters.'], 422);
    }

    try {
        $stmt = db()->prepare('INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)');
        $stmt->execute([$name, $email, password_hash($password, PASSWORD_DEFAULT)]);
        session_regenerate_id(true);
        $_SESSION['user'] = ['id' => (int)db()->lastInsertId(), 'name' => $name, 'email' => $email];
        json_response(['success' => true, 'message' => 'Account created successfully.', 'user' => $_SESSION['user']]);
    } catch (PDOException $e) {
        if ($e->getCode() === '23000') json_response(['success' => false, 'message' => 'An account with this email already exists.'], 409);
        json_response(['success' => false, 'message' => 'Could not create account. Check database configuration.'], 500);
    }
}

if ($action === 'login') {
    require_method('POST');
    $email = strtolower(trim((string)($data['email'] ?? '')));
    $password = (string)($data['password'] ?? '');
    try {
        $stmt = db()->prepare('SELECT id, name, email, password_hash FROM users WHERE email = ?');
        $stmt->execute([$email]);
        $user = $stmt->fetch();
    } catch (Throwable $e) {
        error_log('GameVerse login error: ' . $e->getMessage());
        json_response(['success' => false, 'message' => 'Login service is unavailable. Check the database connection and imported schema.'], 500);
    }
    if (!$user || !password_verify($password, $user['password_hash'])) {
        json_response(['success' => false, 'message' => 'Invalid email or password.'], 401);
    }
    session_regenerate_id(true);
    $_SESSION['user'] = ['id' => (int)$user['id'], 'name' => $user['name'], 'email' => $user['email']];
    json_response(['success' => true, 'message' => 'Login successful.', 'user' => $_SESSION['user']]);
}

if ($action === 'me') {
    json_response(['success' => true, 'user' => $_SESSION['user'] ?? null]);
}

if ($action === 'logout') {
    require_method('POST');
    $_SESSION = [];
    if (ini_get('session.use_cookies')) {
        $params = session_get_cookie_params();
        setcookie(session_name(), '', time() - 42000, $params['path'], $params['domain'], $params['secure'], $params['httponly']);
    }
    session_destroy();
    json_response(['success' => true, 'message' => 'Logged out.']);
}

json_response(['success' => false, 'message' => 'Unknown action.'], 404);
