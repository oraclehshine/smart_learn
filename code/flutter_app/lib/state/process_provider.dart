import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../services/process_manager.dart';
import '../services/ai_service.dart';

final aiServiceProvider = Provider<AIService>((ref) => AIService());

final processManagerProvider = ChangeNotifierProvider<ProcessManager>((ref) {
  return ProcessManager(ref.read(aiServiceProvider));
});
