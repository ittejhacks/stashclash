import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/glass_card.dart';
import '../../../shared/widgets/drip_score_ring.dart';
import '../../../shared/widgets/badges.dart';
import '../../dashboard/providers/dashboard_provider.dart';

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final dash = ref.watch(dashboardProvider);
    // auth state available via ref.watch(authProvider) if needed

    return Scaffold(
      appBar: AppBar(
        title: const Text('Profile'),
        actions: [
          IconButton(icon: const Icon(Icons.settings_outlined), onPressed: () => context.push('/settings')),
        ],
      ),
      body: dash.when(
        loading: () => const Center(child: CircularProgressIndicator(color: AppColors.purple)),
        error: (e, _) => Center(child: Text('$e')),
        data: (d) => ListView(
          padding: const EdgeInsets.all(20),
          children: [
            // User identity
            GlassCard(
              glowColor: AppColors.tierColor(d.tier),
              child: Column(children: [
                Text(d.displayName, style: AppTypography.h2),
                const SizedBox(height: 8),
                Row(mainAxisAlignment: MainAxisAlignment.center, children: [
                  if (d.league != null) LeagueBadge(league: d.league!),
                  const SizedBox(width: 8),
                  TierBadge(tier: d.tier),
                ]),
                const SizedBox(height: 20),
                DripScoreRing(score: d.dripScore, size: 110),
                const SizedBox(height: 8),
                Text('"${Fmt.tierVibe(d.tier)}"', style: AppTypography.bodySmall.copyWith(fontStyle: FontStyle.italic, color: AppColors.textTertiary)),
              ]),
            ),
            const SizedBox(height: 20),

            // Stats grid
            Row(children: [
              Expanded(child: _StatCard('Vault', Fmt.inr(d.vaultBalance), AppColors.success)),
              const SizedBox(width: 12),
              Expanded(child: _StatCard('Invested', Fmt.inr(d.totalInvested), AppColors.purple)),
            ]),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: _StatCard('Streak', '${d.currentStreak} 🔥', AppColors.warning)),
              const SizedBox(width: 12),
              Expanded(child: _StatCard('Total Saves', '${d.totalSaveDays}', AppColors.cyan)),
            ]),
            const SizedBox(height: 12),
            Row(children: [
              Expanded(child: _StatCard('Future Value', Fmt.compact(d.futureValueEstimate), AppColors.violet)),
              const SizedBox(width: 12),
              Expanded(child: _StatCard('Returns', Fmt.pct(d.portfolioReturnsPct), d.portfolioReturnsPct >= 0 ? AppColors.success : AppColors.danger)),
            ]),
            const SizedBox(height: 24),

            // Score history
            Text('SCORE HISTORY', style: AppTypography.label),
            const SizedBox(height: 12),
            FutureBuilder(
              future: ref.read(apiClientProvider).getList('/users/profile/history'),
              builder: (_, snap) {
                if (!snap.hasData) return const Center(child: CircularProgressIndicator(color: AppColors.purple));
                final items = snap.data ?? [];
                if (items.isEmpty) return Text('No history yet', style: AppTypography.bodySmall);
                return Column(children: items.take(10).map((h) => Container(
                  margin: const EdgeInsets.only(bottom: 8),
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(borderRadius: BorderRadius.circular(12), color: AppColors.surfaceLight),
                  child: Row(children: [
                    Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(h['event'] ?? '', style: AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary)),
                      Text(Fmt.timeAgo(h['created_at'] ?? ''), style: AppTypography.bodySmall),
                    ])),
                    Text('${(h['delta'] ?? 0) >= 0 ? '+' : ''}${h['delta']}', style: AppTypography.numSmall.copyWith(fontSize: 14, color: (h['delta'] ?? 0) >= 0 ? AppColors.success : AppColors.danger)),
                  ]),
                )).toList());
              },
            ),
            const SizedBox(height: 20),

            // Quick links
            _LinkTile(icon: Icons.card_giftcard_rounded, label: 'Wrapped', color: AppColors.violet, onTap: () => context.push('/wrapped')),
            _LinkTile(icon: Icons.leaderboard, label: 'Full Leaderboard', color: AppColors.warning, onTap: () => context.push('/leaderboard')),
            const SizedBox(height: 20),
          ],
        ),
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final String label; final String value; final Color color;
  const _StatCard(this.label, this.value, this.color);
  @override
  Widget build(BuildContext context) => GlassCard(
    padding: const EdgeInsets.all(14),
    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(label, style: AppTypography.bodySmall),
      const SizedBox(height: 4),
      Text(value, style: AppTypography.numSmall.copyWith(color: color, fontSize: 16)),
    ]),
  );
}

class _LinkTile extends StatelessWidget {
  final IconData icon; final String label; final Color color; final VoidCallback onTap;
  const _LinkTile({required this.icon, required this.label, required this.color, required this.onTap});
  @override
  Widget build(BuildContext context) => GestureDetector(
    onTap: onTap,
    child: Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(borderRadius: BorderRadius.circular(14), color: AppColors.surfaceLight),
      child: Row(children: [
        Icon(icon, color: color, size: 22),
        const SizedBox(width: 12),
        Text(label, style: AppTypography.bodyLarge),
        const Spacer(),
        Icon(Icons.chevron_right, color: AppColors.textTertiary),
      ]),
    ),
  );
}
