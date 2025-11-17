from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import math

class BurstMetrics(BaseModel):
    watch_time_percentage: float  # 0-100
    completion_rate: float        # 0-100  
    replay_count: int             # raw count
    comment_depth_score: float    # 0-100
    purchase_rate: float          # 0-100 (for Hustle bursts)
    viewer_count: int             # total viewers

class BurstScoringService:
    def __init__(self):
        self.weights = {
            'watch_time': 0.40,
            'completion_rate': 0.25,
            'replay_count': 0.15,
            'comment_depth': 0.10,
            'purchase_rate': 0.10
        }
        
        # Configuration
        self.max_replays_per_thousand = 50  # Considered maximum engagement
        self.min_viewers_for_score = 10     # Minimum viewers to calculate meaningful metrics
    
    def normalize_replay_count(self, replay_count: int, viewer_count: int) -> float:
        """Normalize replay count per 1000 viewers"""
        if viewer_count == 0:
            return 0
            
        replays_per_thousand = (replay_count / viewer_count) * 1000
        
        # Normalize to 0-100 scale based on maximum expected engagement
        normalized = (replays_per_thousand / self.max_replays_per_thousand) * 100
        return min(normalized, 100)  # Cap at 100
    
    def calculate_comment_depth_score(self, comments: List[Dict]) -> float:
        """Calculate comment depth score based on comment quality"""
        if not comments:
            return 0
            
        total_score = 0
        for comment in comments:
            # Score based on comment length (up to 50 points)
            length_score = min(len(comment.get('text', '')) / 10, 5) * 10
            
            # Score based on replies (engagement depth)
            reply_score = len(comment.get('replies', [])) * 5
            
            # Score based on likes (community validation)
            like_score = min(comment.get('likes', 0) / 5, 10)
            
            total_score += length_score + reply_score + like_score
        
        # Average and normalize to 0-100
        avg_score = total_score / len(comments)
        return min(avg_score, 100)
    
    def calculate_burst_score(self, metrics: BurstMetrics, comments: List[Dict] = None) -> float:
        """Calculate BurstScore using the weighted formula"""
        
        # Validate metrics
        if metrics.viewer_count < self.min_viewers_for_score:
            return 0.0  # Not enough viewers for meaningful score
        
        # Calculate comment depth score if comments provided
        if comments is not None:
            metrics.comment_depth_score = self.calculate_comment_depth_score(comments)
        
        normalized_replay = self.normalize_replay_count(
            metrics.replay_count, metrics.viewer_count
        )
        
        # Apply weights to calculate final score
        score = (
            metrics.watch_time_percentage * self.weights['watch_time'] +
            metrics.completion_rate * self.weights['completion_rate'] +
            normalized_replay * self.weights['replay_count'] +
            metrics.comment_depth_score * self.weights['comment_depth'] +
            metrics.purchase_rate * self.weights['purchase_rate']
        )
        
        return round(score, 2)
    
    def calculate_rewards(
        self, 
        burst_score: float, 
        total_scores: List[float],
        base_grant: float = 50.0,
        pool_share: float = 1000.0,
        is_premium: bool = False
    ) -> Dict[str, float]:
        """Calculate token rewards based on BurstScore and ranking"""
        
        if not total_scores:
            return {
                'base_grant': 0,
                'pool_allocation': 0,
                'total_reward': 0,
                'immediate_payout': 0,
                'vested_amount': 0
            }
        
        total_all_scores = sum(total_scores)
        if total_all_scores == 0:
            fraction = 0
        else:
            fraction = burst_score / total_all_scores
        
        # Premium bursts get bonus allocation
        premium_multiplier = 1.5 if is_premium else 1.0
        
        pool_allocation = pool_share * fraction * premium_multiplier
        total_reward = base_grant + pool_allocation
        
        # Apply vesting: 50% immediate, 50% over 14 days
        immediate_payout = total_reward * 0.5
        vested_amount = total_reward * 0.5
        
        return {
            'base_grant': round(base_grant, 2),
            'pool_allocation': round(pool_allocation, 2),
            'total_reward': round(total_reward, 2),
            'immediate_payout': round(immediate_payout, 2),
            'vested_amount': round(vested_amount, 2)
        }
    
    def rank_bursts(self, bursts_with_scores: List[Dict]) -> List[Dict]:
        """Rank bursts by their scores and assign tiers"""
        if not bursts_with_scores:
            return []
        
        # Sort by score descending
        sorted_bursts = sorted(bursts_with_scores, key=lambda x: x['score'], reverse=True)
        
        # Assign ranks and tiers
        for i, burst in enumerate(sorted_bursts):
            burst['rank'] = i + 1
            
            # Assign tiers based on percentile
            percentile = (i / len(sorted_bursts)) * 100
            if percentile < 10:
                burst['tier'] = 'S'
            elif percentile < 30:
                burst['tier'] = 'A'
            elif percentile < 60:
                burst['tier'] = 'B'
            else:
                burst['tier'] = 'C'
        
        return sorted_bursts

# Example usage and testing
if __name__ == "__main__":
    scoring_service = BurstScoringService()
    
    # Test with example data
    test_metrics = BurstMetrics(
        watch_time_percentage=85.0,
        completion_rate=70.0,
        replay_count=25,
        comment_depth_score=75.0,
        purchase_rate=15.0,
        viewer_count=1000
    )
    
    test_comments = [
        {'text': 'This is an amazing video! Learned so much.', 'replies': [{'text': 'I agree!'}], 'likes': 5},
        {'text': 'Great content!', 'replies': [], 'likes': 2},
        {'text': 'Very informative and well presented. The quality is outstanding and the explanations are clear.', 'replies': [{'text': 'Thanks!'}, {'text': 'Well said!'}], 'likes': 8}
    ]
    
    score = scoring_service.calculate_burst_score(test_metrics, test_comments)
    print(f"🎯 Test BurstScore: {score}")
    
    # Test reward calculation
    all_scores = [85.5, 72.3, 68.9, 45.2, 38.7]
    rewards = scoring_service.calculate_rewards(score, all_scores)
    print(f"💰 Test Rewards: {rewards}")
