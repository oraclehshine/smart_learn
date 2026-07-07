import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../state/approval_provider.dart';

class WhitelistDialog extends ConsumerWidget {
  const WhitelistDialog({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(approvalProvider);
    final items = state.whitelist;

    return AlertDialog(
      title: const Text('审批白名单', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
      content: SizedBox(
        width: 420,
        child: items.isEmpty
            ? const Padding(
                padding: EdgeInsets.all(24),
                child: Center(child: Text('暂无白名单规则', style: TextStyle(color: Colors.grey))),
              )
            : ListView.separated(
                shrinkWrap: true,
                itemCount: items.length,
                separatorBuilder: (_, __) => const Divider(height: 1),
                itemBuilder: (context, index) {
                  final item = items[index];
                  return ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(Icons.check_circle_outline, color: Color(0xFF00B894), size: 20),
                    title: Text(item['tool_name'] as String? ?? '', style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w500)),
                    subtitle: Text(item['pattern'] as String? ?? '', style: const TextStyle(fontSize: 12)),
                    trailing: IconButton(
                      icon: const Icon(Icons.close, size: 18),
                      onPressed: () => ref.read(approvalProvider.notifier).removeFromWhitelist(item['id'] as String),
                    ),
                  );
                },
              ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('关闭')),
      ],
    );
  }
}
