import 'package:flutter/material.dart';

/// "Dark Drip" colour palette.
class AppColors {
  AppColors._();

  // ── Backgrounds ───────────────────────────────────
  static const bg = Color(0xFF0A0A0F);
  static const surface = Color(0xFF13131A);
  static const surfaceLight = Color(0xFF1A1A24);
  static const cardBorder = Color(0xFF1E1E2E);

  // ── Glass ─────────────────────────────────────────
  static final glass = Colors.white.withOpacity(0.06);
  static final glassBorder = Colors.white.withOpacity(0.08);

  // ── Brand gradient ────────────────────────────────
  static const purple = Color(0xFF6C5CE7);
  static const violet = Color(0xFFA855F7);
  static const gradient = LinearGradient(
    colors: [purple, violet],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  // ── Accent ────────────────────────────────────────
  static const cyan = Color(0xFF00D2FF);
  static const success = Color(0xFF00E676);
  static const danger = Color(0xFFFF5252);
  static const warning = Color(0xFFFFB74D);

  // ── Text ──────────────────────────────────────────
  static const textPrimary = Colors.white;
  static final textSecondary = Colors.white.withOpacity(0.60);
  static final textTertiary = Colors.white.withOpacity(0.35);

  // ── League colours ────────────────────────────────
  static const pocketLeague = Color(0xFFFFC107);
  static const grindLeague = Color(0xFF00D2FF);
  static const hustleLeague = Color(0xFFFF6D00);
  static const builderLeague = Color(0xFF00E676);

  static Color leagueColor(String league) {
    switch (league) {
      case 'pocket':
        return pocketLeague;
      case 'grind':
        return grindLeague;
      case 'hustle':
        return hustleLeague;
      case 'builder':
        return builderLeague;
      default:
        return purple;
    }
  }

  // ── Tier colours ──────────────────────────────────
  static Color tierColor(String tier) {
    switch (tier) {
      case 'broke_era':
        return const Color(0xFF78909C);
      case 'grinding':
        return const Color(0xFFFFC107);
      case 'building_different':
        return const Color(0xFFFF6D00);
      case 'quietly_wealthy':
        return violet;
      case 'legacy_mode':
        return const Color(0xFFFFD700);
      default:
        return textSecondary;
    }
  }
}
