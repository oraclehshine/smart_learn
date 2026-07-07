import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../state/search_provider.dart';
import 'widgets/search_result_card.dart';
import 'widgets/saved_context_chip.dart';

class SearchScreen extends ConsumerStatefulWidget {
  const SearchScreen({super.key});

  @override
  ConsumerState<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends ConsumerState<SearchScreen> {
  final _searchController = TextEditingController();
  final _nameController = TextEditingController();

  @override
  void dispose() {
    _searchController.dispose();
    _nameController.dispose();
    super.dispose();
  }

  void _handleSearch() {
    ref.read(searchProvider.notifier).search(_searchController.text);
  }

  void _showSaveDialog() {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('保存搜索上下文'),
        content: TextField(
          controller: _nameController,
          decoration: const InputDecoration(
            hintText: '为这些搜索结果命名，如：不等式备课素材',
          ),
          autofocus: true,
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('取消'),
          ),
          FilledButton(
            onPressed: () {
              final name = _nameController.text.trim();
              if (name.isNotEmpty) {
                ref.read(searchProvider.notifier).saveSelectedContext(name);
                _nameController.clear();
                Navigator.pop(ctx);
              }
            },
            child: const Text('保存'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(searchProvider);

    return Column(
      children: [
        _buildSearchBar(context, state),
        if (state.savedContexts.isNotEmpty) _buildSavedContexts(context, state),
        const Divider(height: 1),
        Expanded(
          child: state.isSearching
              ? const Center(child: CircularProgressIndicator())
              : state.results.isEmpty
                  ? _buildEmptySearch(context)
                  : _buildResults(context, state),
        ),
      ],
    );
  }

  Widget _buildSearchBar(BuildContext context, SearchState state) {
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _searchController,
              onSubmitted: (_) => _handleSearch(),
              decoration: InputDecoration(
                hintText: '搜索知识点、题目、视频...',
                prefixIcon: const Icon(Icons.search, size: 20),
                suffixIcon: state.query.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Icons.clear, size: 18),
                        onPressed: () {
                          _searchController.clear();
                          setState(() {});
                        },
                      )
                    : null,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(28),
                  borderSide: BorderSide.none,
                ),
                filled: true,
                contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
              ),
            ),
          ),
          const SizedBox(width: 8),
          IconButton.filled(
            onPressed: _handleSearch,
            icon: const Icon(Icons.send, size: 20),
            style: IconButton.styleFrom(
              backgroundColor: const Color(0xFF6C5CE7),
              foregroundColor: Colors.white,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(14),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSavedContexts(BuildContext context, SearchState state) {
    return SizedBox(
      height: 48,
      child: ListView.separated(
        padding: const EdgeInsets.symmetric(horizontal: 16),
        scrollDirection: Axis.horizontal,
        itemCount: state.savedContexts.length,
        separatorBuilder: (_, __) => const SizedBox(width: 8),
        itemBuilder: (context, index) {
          return SavedContextChip(
            savedContext: state.savedContexts[index],
            onTap: () {
              // Navigate to saved context detail
            },
            onDelete: () {
              ref.read(searchProvider.notifier)
                  .deleteSavedContext(state.savedContexts[index].id);
            },
          );
        },
      ),
    );
  }

  Widget _buildEmptySearch(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.search_outlined, size: 64,
              color: Colors.grey.withAlpha(100)),
          const SizedBox(height: 12),
          Text(
            '搜索网络资源并保存为 Agent 上下文',
            style: Theme.of(context).textTheme.bodyLarge?.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withAlpha(140),
                ),
          ),
        ],
      ),
    );
  }

  Widget _buildResults(BuildContext context, SearchState state) {
    return Column(
      children: [
        if (state.selectedResultIds.isNotEmpty)
          _buildSelectionBar(context, state),
        Expanded(
          child: ListView.builder(
            padding: const EdgeInsets.all(12),
            itemCount: state.results.length,
            itemBuilder: (context, index) {
              final result = state.results[index];
              return SearchResultCard(
                result: result,
                isSelected: state.selectedResultIds.contains(result.id),
                onToggle: () {
                  ref.read(searchProvider.notifier)
                      .toggleResultSelection(result.id);
                },
              );
            },
          ),
        ),
      ],
    );
  }

  Widget _buildSelectionBar(BuildContext context, SearchState state) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Row(
        children: [
          Text('已选 ${state.selectedResultIds.length} 条'),
          const Spacer(),
          TextButton(
            onPressed: () => ref.read(searchProvider.notifier).deselectAll(),
            child: const Text('取消'),
          ),
          const SizedBox(width: 8),
          FilledButton(
            onPressed: _showSaveDialog,
            child: const Text('保存选中'),
            style: FilledButton.styleFrom(
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
