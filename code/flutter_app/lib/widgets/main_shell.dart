import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'app_sidebar.dart';

/// Desktop main shell: sidebar on the left, content area on the right.
/// Uses IndexedStack to preserve page state across navigation.
class MainShell extends ConsumerStatefulWidget {
  final Widget child;

  const MainShell({super.key, required this.child});

  @override
  ConsumerState<MainShell> createState() => _MainShellState();
}

class _MainShellState extends ConsumerState<MainShell> {
  int _currentIndex = 0;

  static const _routes = ['/chat', '/tasks', '/search', '/resources'];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final currentRoute = GoRouterState.of(context).uri.path;
      final idx = _routes.indexOf(currentRoute);
      if (idx >= 0) _currentIndex = idx;
    });
  }

  void _onNavChanged(int index) {
    if (index == _currentIndex) return;
    setState(() => _currentIndex = index);
    GoRouter.of(context).go(_routes[index]);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          AppSidebar(
            selectedIndex: _currentIndex,
            onChanged: _onNavChanged,
          ),
          Expanded(child: widget.child),
        ],
      ),
    );
  }
}
