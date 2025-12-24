from typing import List, Dict, Tuple, Optional
from collections import defaultdict, deque
import random

class Gift:
    # Kelas untuk mempresentasikan hadiah dengan constraints
    def __init__(self, id: int, min_level: int = 1, previous_recipients: set = None):
        self.id = id
        self.min_level = min_level
        self.previous_recipients = previous_recipients or set()

    def can_receive(self, player_id: int, player_level: int) -> bool:
        # cek apakah palyer bisa menerima hadiah
        return (player_level >= self.min_level and player_id not in self.previous_recipients)

class Player:
    # Kelas untuk mempresentasikan player
    def __init__(self, id: int, level: int = 1):
        self.id = id
        self.level = level

class GiftAssigner:
    # Kelas utama untuk memberikan hadiah
    def __init__(self, players: List[Player], gifts: List[Gift]):
        self.players = players
        self.gifts = gifts
        self.n = len(players)
        self.m = len(gifts)

        # build adjacency list: player -> list of eligible gifts
        self.adj = defaultdict(list)
        self._build_adjacency()

        # tracking assigment
        self.gift_to_player = {}
        self.player_to_gift = {}

    def _build_adjacency(self):
        for player in self.players:
            for gift in self.gifts:
                if gift.can_receive(player.id, player.level):
                    self.adj[player.id].append(gift.id)

    def is_possible(self) -> bool:
        # cek apakah pembagian hadiah mungkin dilakukan, menggunakan hall's marriage theorem approximation
        if self.m < self.n:
            return False # tidak mungkin jika jumlah hadiah kurang dari jumlah player
        
        # setiap player harus punya minimal 1 eligible gift
        for player in self.players:
            if len(self.adj[player.id]) == 0:
                return False
            
        # untuk sparse constraints, gunakan greedy approach
        return self._greedy_assigment_possible()
    
    def _greedy_assigment_possible(self) -> bool:
        # cek apakah pembagian hadiah mungkin dilakukan menggunakan greedy approach
        sorted_players = sorted(self.players, key=lambda p: len(self.adj[p.id]))

        available_gifts = set(gift.id for gift in self.gifts)
        for player in sorted_players:
            eligible_gifts = [g for g in self.adj[player.id] if g in available_gifts]

            if not eligible_gifts:
                return False
            
            chosen_gift = self._choose_gift_with_min_conflicts(player.id, eligible_gifts)
            available_gifts.remove(chosen_gift)
        return True
    
    def _choose_gift_with_min_conflicts(self, player_id: int, eligible_gifts: List[int]) -> int:
        # pilih hadiah dengan minimal konflik
        min_conflicts = float('inf')
        best_gift = eligible_gifts[0]

        for gift_id in eligible_gifts:
            conflicts = 0
            for other_player_id in self.adj:
                if other_player_id != player_id and gift_id in self.adj[other_player_id]:
                    conflicts += 1

                if conflicts < min_conflicts:
                    min_conflicts = conflicts
                    best_gift = gift_id
        
        return best_gift
    
    def find_assigment(self) -> Optional[Dict[int, int]]:
        # cari solusi pembagian hadiah
        if not self.is_possible():
            return None
        
        # reset assigments
        self.gift_to_player = {}
        self.player_to_gift = {}

        return self._greedy_assigment()
    
    def _greedy_assigment(self) -> Dict[int, int]:
        # greedy assigment dengan heuristic unntuk optimasi
        sorted_players = sorted(self.players, key=lambda p: len(self.adj[p.id]))

        available_gifts = set(gift.id for gift in self.gifts)
        assigment = {}

        for player in sorted_players:
            eligible_gifts = [g for g in self.adj[player.id] if g in available_gifts]

            if not eligible_gifts:
                if not self._try_backtrack(player.id, available_gifts, assigment):
                    return None
                continue

            # pilih gift dengan heuristic
            chosen_gift = self._choose_gift_with_min_conflicts(player.id, eligible_gifts)
            assigment[player.id] = chosen_gift
            available_gifts.remove(chosen_gift)

        return assigment
    
    def _try_backtrack(self, player_id: int, available_gifts: set, assigment: Dict[int, int]) -> bool:
        # backtrack jika tidak ada solusi
        eligible_gifts = [g for g in self.adj[player_id] if g in available_gifts]

        for gift_id in eligible_gifts:
            assigment[player_id] = gift_id
            available_gifts.remove(gift_id)

            # cek apakah solusi berhasil
            if self._check_remaining_possible(available_gifts, assigment):
                return True
            
            # undo
            del assigment[player_id]
            available_gifts.add(gift_id)

        return False
    
    def _check_remaining_possible(self, available_gifts: set, assigment: Dict[int, int]) -> bool:
        # cek apakah masih ada solusi
        for player in self.players:
            if player.id in assigment:
                continue

            has_available = False
            for gift_id in self.adj[player.id]:
                if gift_id in available_gifts:
                    has_available = True
                    break

            if not has_available:
                return False
        
        return True
    
    def solve_gift_shortage(self) -> Optional[Dict[int, int]]:
        # cari solusi pembagian hadiah
        if self.m >= self.n:
            return self.find_assigment()

        sorted_players = sorted(self.players, key=lambda p: p.level, reverse=True)

        available_gifts = set(gift.id for gift in self.gifts)
        assigment = {}

        # assign gift to player
        for i, player in enumerate(sorted_players): 
            if i >= self.m:
                break

            eligible_gifts = [g for g in self.adj[player.id] if g in available_gifts]

            if not eligible_gifts:
                if not self._reallocate_gift(player, available_gifts, assigment):
                    return None
                continue

            chosen_gift = self._choose_gift_with_min_conflicts(player.id, eligible_gifts)
            assigment[player.id] = chosen_gift
            available_gifts.remove(chosen_gift)

        return assigment

    def _reallocate_gift(self, player: Player, available_gifts: set, assignment: Dict[int, int]) -> bool:
        for assigned_player_id, assigned_gift_id in list(assignment.items()):
            assigned_player = next(p for p in self.players if p.id == assigned_player_id)

            if assigned_player.level < player.level:
                alternative_gifts = [g for g in self.adj[assigned_player_id]
                                    if g in available_gifts]

                if alternative_gifts:
                    # ralokasi
                    del assignment[assigned_player_id]
                    available_gifts.add(assigned_gift_id)

                    # assigned ke player dengan level yang lebih tinggi
                    assignment[player.id] = assigned_gift_id

                    # assigned alternative gift ke player dengan level lebih rendah
                    alt_gift = self._choose_gift_with_min_conflicts(assigned_player_id, alternative_gifts)
                    assignment[assigned_player_id] = alt_gift
                    available_gifts.remove(alt_gift)

                    return True

        return False 


def create_test_case():
    # create players
    players = [
        Player(1, 5), # High level
        Player(2, 3), # Medium level
        Player(3, 1), # Low level
        Player(4, 4), # High level
    ]  

    # create gift dengan contraints
    gifts = [
        Gift(1, min_level=3),
        Gift(2, min_level=1, previous_recipients={2}),
        Gift(3, min_level=2),
        Gift(4, min_level=4),
    ]

    return players, gifts

def main():
    print("Gift Assigment with Constraints")
    print("=" * 50)

    # Test case 1: normal case
    print("\nTest case 1: Normal Case (n=4, m=4)")
    players, gifts = create_test_case()

    assigner = GiftAssigner(players, gifts)

    print(f"Players: {[(p.id, p.level) for p in players]}")
    print(f"Gifts: {[(g.id, g.min_level) for g in gifts]}")

    # cek kemungkinan
    is_possible = assigner.is_possible()
    print(f"Assigment possible: {is_possible}")

    if is_possible:
        assigment = assigner.find_assigment()
        print(f"Assigment: {assigment}")

        # validasi
        print("\n Validation:")
        for player_id, gift_id in assigment.items():
            player = next(p for p in players if p.id == player_id)
            gift = next(g for g in gifts if g.id == gift_id)
            valid = gift.can_receive(player_id, player.level)
            print(f" Player {player_id} (level {player.level}) -> Gift {gift_id}: {valid}")

    # Test case 2: gift shortage
    print("\n Test case 2: Gift Shortage (n=4, m=2)")
    gifts_short = gifts[:2]

    assigner_short = GiftAssigner(players, gifts_short)
    assigment_short = assigner_short.solve_gift_shortage()

    print(f"Assigment with shortage: {assigment_short}/{len(players)}")

    # Test case 3: Large sparse case
    print("\n Test case 3: Large Sparse Case (n=1000, m=1000)")
    large_players = [Player(i, random.randint(1, 10)) for i in range(1000)]
    large_gifts = [Gift(i, min_level=random.randint(1, 8)) for i in range(1000)]
    
    assigner_large = GiftAssigner(large_players, large_gifts)
    is_possible_large = assigner_large.is_possible()
    print(f"Large case possible: {is_possible_large}")

    if is_possible_large:
        assigment_large = assigner_large.find_assigment()
        print(f"Large assigment found: {len(assigment_large) if assigment_large else 0} assigments")


if __name__ == "__main__":
    main()

     
    