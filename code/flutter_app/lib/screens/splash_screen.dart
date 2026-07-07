import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../theme/app_theme.dart';
import '../state/process_provider.dart';

class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({super.key});

  @override
  ConsumerState<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends ConsumerState<SplashScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late final Animation<double> _fadeAnim;
  late final Animation<double> _scaleAnim;
  String _statusText = '正在连接 AI 引擎...';
  bool _error = false;
  bool _checking = false;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 1500),
      vsync: this,
    );
    _fadeAnim = Tween<double>(begin: 0, end: 1).animate(
      CurvedAnimation(parent: _controller, curve: Curves.easeOut),
    );
    _scaleAnim = Tween<double>(begin: 0.8, end: 1.0).animate(
      CurvedAnimation(parent: _controller, curve: Curves.elasticOut),
    );
    _controller.forward();
    _checkHealth();
  }

  Future<void> _checkHealth() async {
    setState(() {
      _error = false;
      _checking = true;
      _statusText = '正在连接 AI 引擎...';
    });

    try {
      final aiService = ref.read(aiServiceProvider);
      final ok = await aiService.healthCheck();
      if (ok && mounted) {
        context.go('/chat');
        return;
      }
    } catch (_) {}

    if (mounted) {
      setState(() {
        _error = true;
        _checking = false;
        _statusText = '无法连接到 AI 引擎，请确认后端已启动';
      });
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            colors: isDark
                ? [const Color(0xFF0F0F1A), const Color(0xFF1E1E3C)]
                : [const Color(0xFFF0F0F5), const Color(0xFFE8E8FF)],
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
          ),
        ),
        child: Center(
          child: AnimatedBuilder(
            animation: _controller,
            builder: (context, child) => Opacity(
              opacity: _fadeAnim.value,
              child: Transform.scale(
                scale: _scaleAnim.value,
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Container(
                      width: 96,
                      height: 96,
                      decoration: BoxDecoration(
                        gradient: AppColors.gradientPrimary,
                        borderRadius: BorderRadius.circular(28),
                        boxShadow: [
                          BoxShadow(
                            color: _error
                                ? Colors.red.withAlpha(80)
                                : AppColors.primary.withAlpha(60),
                            blurRadius: 40,
                            offset: const Offset(0, 16),
                          ),
                        ],
                      ),
                      child: Center(
                        child: _error
                            ? const Icon(Icons.cloud_off, size: 44,
                                color: Colors.white)
                            : const Text('🧠', style: TextStyle(fontSize: 44)),
                      ),
                    ),
                    const SizedBox(height: 32),
                    Text(
                      'Smart Learn',
                      style: Theme.of(context).textTheme.headlineMedium?.copyWith(
                            fontWeight: FontWeight.w800,
                            color: isDark ? Colors.white : AppColors.textPrimaryLight,
                          ),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'AI 数学教学助手',
                      style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                            color: isDark
                                ? Colors.white.withAlpha(180)
                                : AppColors.textSecondaryLight,
                          ),
                    ),
                    const SizedBox(height: 32),
                    if (_checking)
                      const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(strokeWidth: 2),
                      ),
                    if (_error)
                      TextButton.icon(
                        onPressed: _checkHealth,
                        icon: const Icon(Icons.refresh, size: 18),
                        label: const Text('重试连接'),
                      ),
                    const SizedBox(height: 8),
                    Text(
                      _statusText,
                      style: TextStyle(
                        fontSize: 13,
                        color: _error
                            ? Colors.red.withAlpha(200)
                            : isDark
                                ? Colors.white.withAlpha(150)
                                : AppColors.textSecondaryLight,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
