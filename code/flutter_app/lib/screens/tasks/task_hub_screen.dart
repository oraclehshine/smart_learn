import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../state/task_provider.dart';
import '../../models/task_info.dart';
import '../../dialogs/task_form_dialog.dart';
import '../../dialogs/task_progress_dialog.dart';
import 'widgets/task_card.dart';

class TaskHubScreen extends ConsumerWidget {
  const TaskHubScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(taskProvider);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildHeader(context),
        const Divider(height: 1),
        Expanded(
          child: LayoutBuilder(
            builder: (context, constraints) {
              final crossAxisCount = constraints.maxWidth > 900 ? 3 : 2;
              return GridView.builder(
                padding: const EdgeInsets.all(16),
                gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: crossAxisCount,
                  mainAxisSpacing: 12,
                  crossAxisSpacing: 12,
                  childAspectRatio: 0.85,
                ),
                itemCount: state.tasks.length,
                itemBuilder: (context, index) {
                  return TaskCard(
                    task: state.tasks[index],
                    onTap: () => _openTaskForm(context, ref, state.tasks[index]),
                  );
                },
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildHeader(BuildContext context) {
    return Container(
      padding: const EdgeInsets.fromLTRB(24, 20, 24, 16),
      child: Row(
        children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                '任务中心',
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 4),
              Text(
                '选择一个任务开始使用 AI 教学助手',
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                      color: Theme.of(context).colorScheme.onSurface.withAlpha(140),
                    ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Future<void> _openTaskForm(BuildContext context, WidgetRef ref, TaskInfo task) async {
    final params = await showDialog<Map<String, dynamic>>(
      context: context,
      builder: (_) => TaskFormDialog(taskType: task.type),
    );
    if (params == null || !context.mounted) return;

    // Execute task
    final notifier = ref.read(taskProvider.notifier);

    // Show progress dialog
    if (context.mounted) {
      showDialog(
        context: context,
        barrierDismissible: false,
        builder: (_) => const TaskProgressDialog(
          title: '任务执行中',
          steps: ['准备中...'],
          currentStep: 0,
        ),
      );
    }

    await notifier.executeTask(task.type, params);
  }
}
