import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../state/resource_provider.dart';
import '../../models/file_info.dart';
import 'widgets/file_browser.dart';

class ResourceScreen extends ConsumerStatefulWidget {
  const ResourceScreen({super.key});

  @override
  ConsumerState<ResourceScreen> createState() => _ResourceScreenState();
}

class _ResourceScreenState extends ConsumerState<ResourceScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref.read(resourceProvider.notifier).init();
    });
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(resourceProvider);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildHeader(context, state),
        if (state.stats != null) _buildStorageBar(context, state.stats!),
        _buildFilterChips(context, state),
        const Divider(height: 1),
        Expanded(
          child: state.isLoading
              ? const Center(child: CircularProgressIndicator())
              : state.filteredFiles.isEmpty
                  ? _buildEmptyState(context)
                  : FileBrowser(
                      files: state.filteredFiles,
                      viewMode: state.viewMode,
                      onDelete: (path) {
                        ref.read(resourceProvider.notifier).deleteFile(path);
                      },
                    ),
        ),
      ],
    );
  }

  Widget _buildHeader(BuildContext context, ResourceState state) {
    return Container(
      padding: const EdgeInsets.fromLTRB(24, 20, 24, 16),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '资料管理',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                        fontWeight: FontWeight.w700,
                      ),
                ),
              ],
            ),
          ),
          IconButton(
            icon: const Icon(Icons.search, size: 22),
            onPressed: () {},
          ),
          IconButton(
            icon: Icon(
              state.viewMode == FileViewMode.list
                  ? Icons.grid_view
                  : Icons.view_list,
              size: 22,
            ),
            tooltip: state.viewMode == FileViewMode.list ? '切换网格视图' : '切换列表视图',
            onPressed: () => ref.read(resourceProvider.notifier).toggleViewMode(),
          ),
        ],
      ),
    );
  }

  Widget _buildStorageBar(BuildContext context, StorageStats stats) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 24),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(
                '存储: ${stats.usedFormatted}',
                style: Theme.of(context).textTheme.labelSmall,
              ),
              const Spacer(),
              Text(
                '${(stats.usageRatio * 100).toStringAsFixed(0)}%',
                style: Theme.of(context).textTheme.labelSmall,
              ),
            ],
          ),
          const SizedBox(height: 4),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: stats.usageRatio,
              minHeight: 4,
              backgroundColor: Theme.of(context).colorScheme.surfaceContainerHighest,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFilterChips(BuildContext context, ResourceState state) {
    const filters = [
      (null, '全部'),
      (FileType.lessonPlan, '教案'),
      (FileType.paper, '试卷'),
      (FileType.document, '文档'),
      (FileType.ppt, 'PPT'),
      (FileType.analysis, '分析'),
      (FileType.resource, '资源'),
    ];

    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 8),
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Row(
          children: filters.map((f) {
            final (type, label) = f;
            final isSelected = type == state.filterType;
            return Padding(
              padding: const EdgeInsets.only(right: 8),
              child: FilterChip(
                label: Text(label),
                selected: isSelected,
                onSelected: (_) {
                  ref.read(resourceProvider.notifier).setFilter(type);
                },
                selectedColor: const Color(0xFF6C5CE7).withAlpha(40),
                checkmarkColor: const Color(0xFF6C5CE7),
                side: BorderSide(
                  color: isSelected
                      ? const Color(0xFF6C5CE7).withAlpha(80)
                      : Colors.grey.withAlpha(40),
                ),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
            );
          }).toList(),
        ),
      ),
    );
  }

  Widget _buildEmptyState(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.folder_open, size: 64,
              color: Colors.grey.withAlpha(100)),
          const SizedBox(height: 12),
          Text(
            '暂无资料文件',
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withAlpha(140),
                ),
          ),
          const SizedBox(height: 4),
          Text(
            '执行任务后生成的文件将显示在这里',
            style: Theme.of(context).textTheme.bodySmall?.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withAlpha(100),
                ),
          ),
        ],
      ),
    );
  }
}
