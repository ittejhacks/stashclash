import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';

class LeaderboardScreen extends ConsumerStatefulWidget {
  const LeaderboardScreen({super.key});
  @override
  ConsumerState<LeaderboardScreen> createState() => _LeaderboardScreenState();
}

class _LeaderboardScreenState extends ConsumerState<LeaderboardScreen> with TickerProviderStateMixin {
  late TabController _tabs;
  final _leagues = ['pocket', 'grind', 'hustle', 'builder'];

  @override
  void initState() { super.initState(); _tabs = TabController(length: 4, vsync: this); }
  @override
  void dispose() { _tabs.dispose(); super.dispose(); }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Leaderboard'),
        bottom: TabBar(
          controller: _tabs,
          indicatorColor: AppColors.purple,
          labelColor: AppColors.textPrimary,
          unselectedLabelColor: AppColors.textTertiary,
          labelStyle: AppTypography.pill,
          tabs: _leagues.map((l) => Tab(text: '${Fmt.leagueEmoji(l)} ${l[0].toUpperCase()}${l.substring(1)}')).toList(),
        ),
      ),
      body: TabBarView(
        controller: _tabs,
        children: _leagues.map((l) => _LeagueTab(league: l, ref: ref)).toList(),
      ),
    );
  }
}

class _LeagueTab extends StatelessWidget {
  final String league;
  final WidgetRef ref;
  const _LeagueTab({required this.league, required this.ref});

  @override
  Widget build(BuildContext context) {
    return FutureBuilder(
      future: ref.read(apiClientProvider).get('/leaderboard/$league', query: {'limit': '50'}),
      builder: (ctx, snap) {
        if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: AppColors.purple));
        final data = snap.data!;
        final entries = data['entries'] as List? ?? [];
        if (entries.isEmpty) return Center(child: Text('No rankings yet', style: AppTypography.bodyMedium));
        return ListView.builder(
          padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
          itemCount: entries.length,
          itemBuilder: (_, i) {
            final e = entries[i];
            final isCurrent = e['is_current_user'] == true;
            return _RankTile(
              rank: e['rank'] ?? i + 1,
              name: e['display_name'] ?? '',
              score: (e['composite_score'] ?? 0).toDouble(),
              tier: e['tier'] ?? 'broke_era',
              isCurrentUser: isCurrent,
            ).animate().fadeIn(delay: (i * 40).ms, duration: 250.ms);
          },
        );
      },
    );
  }
}

class _RankTile extends StatelessWidget {
  final int rank; final String name; final double score; final String tier; final bool isCurrentUser;
  const _RankTile({required this.rank, required this.name, required this.score, required this.tier, this.isCurrentUser = false});

  @override
  Widget build(BuildContext context) {
    final medal = rank == 1 ? '🥇' : rank == 2 ? '🥈' : rank == 3 ? '🥉' : null;
    return Container(
      margin: const EdgeInsets.only(bottom: 8),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(14),
        color: isCurrentUser ? AppColors.purple.withOpacity(0.1) : AppColors.surfaceLight,
        border: isCurrentUser ? Border.all(color: AppColors.purple.withOpacity(0.25)) : null,
      ),
      child: Row(children: [
        SizedBox(width: 32, child: medal != null ? Text(medal, style: const TextStyle(fontSize: 20)) : Text('#$rank', style: AppTypography.bodyMedium.copyWith(fontWeight: FontWeight.w700))),
        const SizedBox(width: 12),
        Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(isCurrentUser ? '$name (You)' : name, style: AppTypography.bodyMedium.copyWith(color: isCurrentUser ? AppColors.purple : AppColors.textPrimary, fontWeight: FontWeight.w500)),
          Text('${Fmt.tierEmoji(tier)} ${Fmt.tierLabel(tier)}', style: AppTypography.bodySmall.copyWith(color: AppColors.tierColor(tier))),
        ])),
        Text(score.toStringAsFixed(1), style: AppTypography.numSmall.copyWith(fontSize: 16)),
      ]),
    );
  }
}
