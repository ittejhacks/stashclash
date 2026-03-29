import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';

class NotificationsScreen extends ConsumerStatefulWidget {
  const NotificationsScreen({super.key});
  @override
  ConsumerState<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends ConsumerState<NotificationsScreen> {
  bool _loading = true;
  List<dynamic> _notifications = [];
  int _unread = 0;

  @override
  void initState() { super.initState(); _fetch(); }

  Future<void> _fetch() async {
    try {
      final res = await ref.read(apiClientProvider).get('/notifications');
      setState(() { _notifications = res['notifications'] ?? []; _unread = res['unread_count'] ?? 0; _loading = false; });
    } catch (_) { setState(() => _loading = false); }
  }

  Future<void> _markRead() async {
    await ref.read(apiClientProvider).post('/notifications/read-all');
    setState(() => _unread = 0);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('Notifications${_unread > 0 ? ' ($_unread)' : ''}'),
        actions: [
          if (_unread > 0) TextButton(onPressed: _markRead, child: Text('Read all', style: AppTypography.pill.copyWith(color: AppColors.purple))),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator(color: AppColors.purple))
          : _notifications.isEmpty
              ? Center(child: Column(mainAxisSize: MainAxisSize.min, children: [
                  const Text('🔔', style: TextStyle(fontSize: 48)),
                  const SizedBox(height: 12),
                  Text('All clear!', style: AppTypography.bodyLarge),
                  Text('No notifications yet.', style: AppTypography.bodySmall),
                ]))
              : ListView.builder(
                  padding: const EdgeInsets.all(20),
                  itemCount: _notifications.length,
                  itemBuilder: (_, i) {
                    final n = _notifications[i];
                    final isRead = n['is_read'] == true;
                    return Container(
                      margin: const EdgeInsets.only(bottom: 10),
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        borderRadius: BorderRadius.circular(14),
                        color: isRead ? AppColors.surfaceLight : AppColors.purple.withOpacity(0.06),
                        border: isRead ? null : Border.all(color: AppColors.purple.withOpacity(0.12)),
                      ),
                      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text(_typeIcon(n['type']), style: const TextStyle(fontSize: 20)),
                        const SizedBox(width: 12),
                        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                          Text(n['title'] ?? '', style: AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary, fontWeight: isRead ? FontWeight.w400 : FontWeight.w600)),
                          const SizedBox(height: 2),
                          Text(n['message'] ?? '', style: AppTypography.bodySmall),
                          const SizedBox(height: 4),
                          Text(Fmt.timeAgo(n['created_at'] ?? ''), style: AppTypography.bodySmall.copyWith(fontSize: 10)),
                        ])),
                      ]),
                    );
                  },
                ),
    );
  }

  String _typeIcon(String? t) => switch (t) { 'achievement' => '🏆', 'streak' => '🔥', 'villain' => '😈', 'redemption' => '💪', 'sweep' => '🔁', 'league' => '🏅', _ => '📢' };
}
