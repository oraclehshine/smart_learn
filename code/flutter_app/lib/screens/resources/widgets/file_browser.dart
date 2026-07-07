import 'package:flutter/material.dart';
import '../../../models/file_info.dart';

class FileBrowser extends StatelessWidget {
  final List<FileInfo> files;
  final FileViewMode viewMode;
  final ValueChanged<String> onDelete;

  const FileBrowser({
    super.key,
    required this.files,
    required this.viewMode,
    required this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    if (viewMode == FileViewMode.grid) {
      return _buildGrid(context);
    }
    return _buildList(context);
  }

  Widget _buildList(BuildContext context) {
    return ListView.builder(
      padding: const EdgeInsets.all(12),
      itemCount: files.length,
      itemBuilder: (context, index) {
        final file = files[index];
        return _buildListTile(context, file);
      },
    );
  }

  Widget _buildGrid(BuildContext context) {
    return GridView.builder(
      padding: const EdgeInsets.all(12),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        mainAxisSpacing: 8,
        crossAxisSpacing: 8,
        childAspectRatio: 0.9,
      ),
      itemCount: files.length,
      itemBuilder: (context, index) {
        final file = files[index];
        return _buildGridTile(context, file);
      },
    );
  }

  Widget _buildListTile(BuildContext context, FileInfo file) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Container(
      margin: const EdgeInsets.only(bottom: 6),
      decoration: BoxDecoration(
        color: isDark
            ? Colors.white.withAlpha(15)
            : Colors.white.withAlpha(200),
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          color: isDark ? Colors.white.withAlpha(10) : Colors.black.withAlpha(8),
        ),
      ),
      child: ListTile(
        leading: _fileIcon(file.type),
        title: Text(
          file.name,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: const TextStyle(fontSize: 14),
        ),
        subtitle: Text(
          '${file.typeLabel} · ${file.sizeFormatted} · ${_formatDate(file.modifiedAt)}',
          style: Theme.of(context).textTheme.labelSmall,
        ),
        trailing: PopupMenuButton<String>(
          icon: const Icon(Icons.more_horiz, size: 18),
          itemBuilder: (_) => [
            const PopupMenuItem(value: 'delete', child: Text('删除')),
          ],
          onSelected: (action) {
            if (action == 'delete') onDelete(file.path);
          },
        ),
        contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
        onTap: () {
          // TODO: navigate to file preview
        },
      ),
    );
  }

  Widget _buildGridTile(BuildContext context, FileInfo file) {
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return GestureDetector(
      onTap: () {
        // TODO: navigate to file preview
      },
      child: Container(
        decoration: BoxDecoration(
          color: isDark
              ? Colors.white.withAlpha(15)
              : Colors.white.withAlpha(200),
          borderRadius: BorderRadius.circular(16),
          border: Border.all(
            color: isDark ? Colors.white.withAlpha(10) : Colors.black.withAlpha(8),
          ),
        ),
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _fileIcon(file.type, size: 32),
            const SizedBox(height: 8),
            Text(
              file.name,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500),
            ),
            const Spacer(),
            Text(
              '${file.sizeFormatted} · ${_formatDate(file.modifiedAt)}',
              style: Theme.of(context).textTheme.labelSmall,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
            ),
          ],
        ),
      ),
    );
  }

  Widget _fileIcon(FileType type, {double size = 24}) {
    IconData icon;
    Color color;
    switch (type) {
      case FileType.lessonPlan:
        icon = Icons.description;
        color = const Color(0xFF6C5CE7);
      case FileType.paper:
        icon = Icons.assignment;
        color = const Color(0xFF00CEC9);
      case FileType.document:
        icon = Icons.article;
        color = const Color(0xFF74B9FF);
      case FileType.ppt:
        icon = Icons.slideshow;
        color = const Color(0xFFFD79A8);
      case FileType.analysis:
        icon = Icons.analytics;
        color = const Color(0xFF00B894);
      case FileType.resource:
        icon = Icons.library_books;
        color = const Color(0xFFFDCB6E);
      case FileType.other:
        icon = Icons.insert_drive_file;
        color = Colors.grey;
    }
    return Icon(icon, size: size, color: color);
  }

  String _formatDate(DateTime date) {
    return '${date.month.toString().padLeft(2, '0')}/${date.day.toString().padLeft(2, '0')}';
  }
}
