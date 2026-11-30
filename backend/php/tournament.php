<?php
declare(strict_types=1);
session_start();
require_once __DIR__ . '/config.php';
require_method('POST');
$data = request_data();

$tournament = trim((string)($data['tournament_name'] ?? ''));
$player = trim((string)($data['player_name'] ?? ''));
$email = trim((string)($data['email'] ?? ''));
$team = trim((string)($data['team_name'] ?? ''));

if ($tournament === '' || $player === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) {
    json_response(['success' => false, 'message' => 'Tournament, player name and valid email are required.'], 422);
}
$userId = isset($_SESSION['user']['id']) ? (int)$_SESSION['user']['id'] : null;
try {
    $stmt = db()->prepare('INSERT INTO tournament_registrations (user_id, tournament_name, player_name, email, team_name) VALUES (?, ?, ?, ?, ?)');
    $stmt->execute([$userId, $tournament, $player, $email, $team ?: null]);
    json_response(['success' => true, 'message' => 'Tournament registration saved.']);
} catch (Throwable $e) {
    error_log('GameVerse tournament error: ' . $e->getMessage());
    json_response(['success' => false, 'message' => 'Could not save registration. Check the database connection and imported schema.'], 500);
}
