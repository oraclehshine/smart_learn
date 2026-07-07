import 'package:flutter/material.dart';

class AppColors {
  // Primary palette
  static const primary = Color(0xFF6C5CE7);
  static const primaryLight = Color(0xFFA29BFE);
  static const primaryDark = Color(0xFF4834D4);
  static const secondary = Color(0xFF00CEC9);
  static const accent = Color(0xFFFD79A8);

  // Light mode
  static const backgroundLight = Color(0xFFF0F0F5);
  static const surfaceLight = Color(0xFFFFFFFF);
  static const textPrimaryLight = Color(0xFF1A1A2E);
  static const textSecondaryLight = Color(0xFF6B7280);

  // Dark mode
  static const backgroundDark = Color(0xFF0F0F1A);
  static const surfaceDark = Color(0xFF1E1E3C);
  static const textPrimaryDark = Color(0xFFE8E8F0);
  static const textSecondaryDark = Color(0xFF9CA3AF);

  // Functional
  static const success = Color(0xFF00B894);
  static const warning = Color(0xFFFDCB6E);
  static const error = Color(0xFFE17055);
  static const info = Color(0xFF74B9FF);

  // Glass
  static const glassBorder = Color(0x33FFFFFF);
  static const glassBorderLight = Color(0x1A000000);

  // Gradients
  static const gradientPrimary = LinearGradient(
    colors: [primary, primaryLight],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  static const gradientAccent = LinearGradient(
    colors: [secondary, info],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );
}
