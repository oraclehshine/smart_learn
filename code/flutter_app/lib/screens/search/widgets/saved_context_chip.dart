import 'package:flutter/material.dart';
import '../../../models/search_result.dart';

class SavedContextChip extends StatelessWidget {
  final SavedSearchContext savedContext;
  final VoidCallback onTap;
  final VoidCallback onDelete;

  const SavedContextChip({
    super.key,
    required this.savedContext,
    required this.onTap,
    required this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        decoration: BoxDecoration(
          gradient: LinearGradient(
            colors: isDark
                ? [Colors.white.withAlpha(25), Colors.white.withAlpha(10)]
                : [const Color(0xFF6C5CE7).withAlpha(20), const Color(0xFFA29BFE).withAlpha(10)],
          ),
          border: Border.all(
            color: const Color(0xFF6C5CE7).withAlpha(50),
          ),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.bookmark, size: 14, color: Color(0xFF6C5CE7)),
            const SizedBox(width: 6),
            Text(
              savedContext.name,
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: const Color(0xFF6C5CE7),
                    fontWeight: FontWeight.w600,
                  ),
            ),
            const SizedBox(width: 4),
            GestureDetector(
              onTap: onDelete,
              child: Icon(Icons.close, size: 14,
                  color: Theme.of(context).colorScheme.onSurface.withAlpha(100)),
            ),
          ],
        ),
      ),
    );
  }
}
