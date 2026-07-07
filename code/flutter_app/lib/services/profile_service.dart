import 'dart:convert';
import 'dart:io';
import 'package:flutter/foundation.dart';
import '../models/teacher_profile.dart';
import '../models/model_config.dart';

class ProfileService {
  final String _basePath;
  final Map<String, String> _memoryStore = {};

  ProfileService(this._basePath);

  Future<String> _readFile(String relativePath) async {
    if (kIsWeb) return _memoryStore[relativePath] ?? '';
    try {
      final file = File('$_basePath/$relativePath');
      if (!file.existsSync()) return '';
      return await file.readAsString();
    } catch (_) {
      return _memoryStore[relativePath] ?? '';
    }
  }

  Future<void> _writeFile(String relativePath, String content) async {
    _memoryStore[relativePath] = content;
    if (kIsWeb) return;
    try {
      final file = File('$_basePath/$relativePath');
      await file.writeAsString(content);
    } catch (_) {}
  }

  // ─── Teacher Profile ───

  Future<TeacherProfile> getProfile() async {
    try {
      final content = await _readFile('profile.json');
      if (content.isEmpty) return const TeacherProfile();
      return TeacherProfile.fromJson(jsonDecode(content) as Map<String, dynamic>);
    } catch (_) {
      return const TeacherProfile();
    }
  }

  Future<void> saveProfile(TeacherProfile profile) async {
    await _writeFile('profile.json', jsonEncode(profile.toJson()));
  }

  // ─── Model Configs ───

  Future<List<ModelConfig>> getModelConfigs() async {
    try {
      final content = await _readFile('model_configs.json');
      if (content.isEmpty) return [];
      final list = jsonDecode(content) as List<dynamic>;
      return list.map((e) => ModelConfig.fromJson(e as Map<String, dynamic>)).toList();
    } catch (_) {
      return [];
    }
  }

  Future<void> saveModelConfigs(List<ModelConfig> configs) async {
    await _writeFile('model_configs.json', jsonEncode(configs.map((c) => c.toJson()).toList()));
  }

  Future<void> saveModelConfig(ModelConfig config) async {
    final configs = await getModelConfigs();
    final idx = configs.indexWhere((c) => c.id == config.id);
    if (idx >= 0) {
      configs[idx] = config;
    } else {
      configs.add(config);
    }
    await saveModelConfigs(configs);
  }

  Future<void> deleteModelConfig(String id) async {
    final configs = await getModelConfigs();
    configs.removeWhere((c) => c.id == id);
    await saveModelConfigs(configs);
  }

  Future<void> setDefaultModelConfig(String id, String type) async {
    final configs = await getModelConfigs();
    for (var i = 0; i < configs.length; i++) {
      if (configs[i].type == type) {
        configs[i] = configs[i].copyWith(isDefault: configs[i].id == id);
      }
    }
    await saveModelConfigs(configs);
  }

  // ─── Test Connection ───

  Future<Map<String, dynamic>> testConnection(ModelConfig config) async {
    if (kIsWeb) {
      return {'success': false, 'error': '连接测试暂不支持 Web 端'};
    }
    try {
      final sw = Stopwatch()..start();
      final client = HttpClient();
      try {
        final uri = Uri.parse('${config.url}/models');
        final request = await client.getUrl(uri);
        request.headers.set('Authorization', 'Bearer ${config.apiKey}');
        final response = await request.close();
        sw.stop();
        if (response.statusCode == 200) {
          return {'success': true, 'latency_ms': sw.elapsedMilliseconds};
        }
        return {'success': false, 'error': 'HTTP ${response.statusCode}'};
      } finally {
        client.close();
      }
    } catch (e) {
      return {'success': false, 'error': e.toString()};
    }
  }

  // ─── Approval Whitelist ───

  Future<List<Map<String, dynamic>>> getWhitelist() async {
    try {
      final content = await _readFile('approval_whitelist.json');
      if (content.isEmpty) return [];
      final list = jsonDecode(content) as List<dynamic>;
      return list.map((e) => e as Map<String, dynamic>).toList();
    } catch (_) {
      return [];
    }
  }

  Future<void> saveWhitelist(List<Map<String, dynamic>> items) async {
    await _writeFile('approval_whitelist.json', jsonEncode(items));
  }

  Future<void> addToWhitelist(String toolName, String pattern) async {
    final items = await getWhitelist();
    items.add({
      'id': '${toolName}_$pattern',
      'tool_name': toolName,
      'pattern': pattern,
      'created_at': DateTime.now().toIso8601String(),
    });
    await saveWhitelist(items);
  }

  Future<void> removeFromWhitelist(String id) async {
    final items = await getWhitelist();
    items.removeWhere((e) => e['id'] == id);
    await saveWhitelist(items);
  }

  // ─── Avatar ───

  Future<String?> getAvatarPath() async {
    if (kIsWeb) return null;
    try {
      final file = File('$_basePath/avatar.png');
      if (file.existsSync()) return file.path;
    } catch (_) {}
    return null;
  }

  Future<void> saveAvatar(String sourcePath) async {
    if (kIsWeb) return;
    try {
      final dest = File('$_basePath/avatar.png');
      await File(sourcePath).copy(dest.path);
    } catch (_) {}
  }

  // ─── Settings ───

  Future<Map<String, String>> getSettings() async {
    try {
      final content = await _readFile('settings.json');
      if (content.isEmpty) return {};
      final map = jsonDecode(content) as Map<String, dynamic>;
      return map.map((k, v) => MapEntry(k, v.toString()));
    } catch (_) {
      return {};
    }
  }

  Future<void> saveSettings(Map<String, String> settings) async {
    await _writeFile('settings.json', jsonEncode(settings));
  }

  Future<String?> getSetting(String key) async {
    final settings = await getSettings();
    return settings[key];
  }

  Future<void> setSetting(String key, String value) async {
    final settings = await getSettings();
    settings[key] = value;
    await saveSettings(settings);
  }
}
