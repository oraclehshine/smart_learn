import 'package:flutter/material.dart';
import 'app_theme.dart';

class GlassTheme {
  // ── Glass panel variants ──────────────────────────────────

  static BoxDecoration standardGlass({required bool isDark}) {
    return BoxDecoration(
      gradient: LinearGradient(
        colors: isDark
            ? [Colors.white.withAlpha(30), Colors.white.withAlpha(15)]
            : [Colors.white.withAlpha(215), Colors.white.withAlpha(180)],
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
      ),
      border: Border.all(
        color: isDark ? Colors.white.withAlpha(25) : Colors.white.withAlpha(76),
        width: 1,
      ),
      borderRadius: BorderRadius.circular(20),
      boxShadow: [
        BoxShadow(
          color: AppColors.primary.withAlpha(isDark ? 30 : 20),
          blurRadius: 32,
          offset: const Offset(0, 8),
        ),
        BoxShadow(
          color: Colors.black.withAlpha(isDark ? 15 : 6),
          blurRadius: 8,
          offset: const Offset(0, 2),
        ),
      ],
    );
  }

  static BoxDecoration darkGlass() {
    return BoxDecoration(
      gradient: LinearGradient(
        colors: [Colors.white.withAlpha(30), Colors.white.withAlpha(18)],
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
      ),
      border: Border.all(color: Colors.white.withAlpha(20), width: 1),
      borderRadius: BorderRadius.circular(24),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withAlpha(46),
          blurRadius: 60,
          offset: const Offset(0, 20),
        ),
      ],
    );
  }

  static BoxDecoration lightGlass() {
    return BoxDecoration(
      color: Colors.white.withAlpha(140),
      border: Border(
        top: BorderSide(color: Colors.white.withAlpha(76), width: 1),
      ),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withAlpha(15),
          blurRadius: 20,
          offset: const Offset(0, -2),
        ),
      ],
    );
  }

  static BoxDecoration highlightGlass({required bool isDark}) {
    return BoxDecoration(
      gradient: LinearGradient(
        colors: isDark
            ? [Colors.white.withAlpha(35), Colors.white.withAlpha(20)]
            : [Colors.white.withAlpha(235), Colors.white.withAlpha(200)],
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
      ),
      border: Border.all(
        color: isDark ? Colors.white.withAlpha(30) : AppColors.primary.withAlpha(50),
        width: 1.5,
      ),
      borderRadius: BorderRadius.circular(28),
      boxShadow: [
        BoxShadow(
          color: AppColors.primary.withAlpha(isDark ? 20 : 15),
          blurRadius: 24,
          offset: const Offset(0, 4),
        ),
      ],
    );
  }

  // ── Shadows ───────────────────────────────────────────────

  static List<BoxShadow> floatShadow({required bool isDark}) => [
        BoxShadow(
          color: AppColors.primary.withAlpha(isDark ? 30 : 20),
          blurRadius: 32,
          offset: const Offset(0, 8),
        ),
        BoxShadow(
          color: Colors.black.withAlpha(isDark ? 15 : 6),
          blurRadius: 8,
          offset: const Offset(0, 2),
        ),
      ];

  static List<BoxShadow> popupShadow() => [
        BoxShadow(
          color: Colors.black.withAlpha(46),
          blurRadius: 60,
          offset: const Offset(0, 20),
        ),
        BoxShadow(
          color: Colors.white.withAlpha(38),
          blurRadius: 0,
          offset: const Offset(0, 0),
          spreadRadius: 1,
        ),
      ];

  static List<BoxShadow> navShadow() => [
        BoxShadow(
          color: Colors.black.withAlpha(15),
          blurRadius: 20,
          offset: const Offset(0, -2),
        ),
      ];

  // ── Border radius ─────────────────────────────────────────

  static const cardRadius = Radius.circular(20);
  static const popupRadius = Radius.circular(24);
  static const inputRadius = Radius.circular(28);
  static const bubbleRadius = Radius.circular(16);
  static const chipRadius = Radius.circular(12);

  // ── Blur values ───────────────────────────────────────────

  static const standardBlur = 20.0;
  static const darkBlur = 24.0;
  static const lightBlur = 12.0;
  static const highlightBlur = 16.0;
}
