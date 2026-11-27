from datetime import datetime, date

class Node:
  def __init__(self, data):
    self.data = data
    self.next = None

class LinkedQueue:
  def __init__(self):
    self.head = None
    self.tail = None
    self._size = 0

  def enqueue(self, item): # O(1)
    new_node = Node(item)
    if self.tail is None:
      self.head = new_node
      self.tail = new_node
    else:
      self.tail.next = new_node
      self.tail = new_node
    self._size += 1

  def dequeue(self): # O(1)
    if self.head is None:
      return None
    data = self.head.data
    self.head = self.head.next
    self._size -= 1
    if self.head is None:
      self.tail = None
    return data

  def is_empty(self):
    return self.head is None

  def size(self):
    return self._size


def create_board(): # O(1)
  return {
    "Urgent": [],
    "1 Week": [],
    "1 Month": [],
    "Later": [],
    "history": [],
    "notifications": LinkedQueue()
  }

def new_id(board): # O(n)
  total_id = 0
  for list_name in ["Urgent", "1 Week", "1 Month", "Later"]:
    total_id += len(board[list_name])
  return total_id

def parse_due_date(due_str):
  current_year = datetime.now().year
  try:
    parsed = datetime.strptime(due_str, "%b %d")
    return parsed.replace(year=current_year).date()
  except ValueError:
    try:
      parsed = datetime.strptime(due_str, "%B %d")
      return parsed.replace(year=current_year).date()
    except ValueError:
      return date.today()

def determine_urgency_list(due_date_obj):
  today = date.today()
  delta = (due_date_obj - today).days
  
  if delta <= 7:
    return "1 Week"
  elif delta <= 30:
    return "1 Month"
  else:
    return "Later"

def add_card(board, title, description, due, assignee, labels): # O(1)
  due_date_obj = parse_due_date(due)
  target_list = determine_urgency_list(due_date_obj)
  
  card = {
    "id": new_id(board),
    "title": title,
    "description": description,
    "due date": due,
    "due_date_obj": due_date_obj,
    "assignee": assignee,
    "labels": labels
  }
  board[target_list].append(card)
  
  board["history"].append(("add", card, target_list))
  board["notifications"].enqueue(("add", f"Card '{title}' added to {target_list}"))
  
  print(f"✅ Card added successfully to '{target_list}' with ID {card['id']}.")
  return card

def edit_card(board, card_id, title=None, description=None, due=None, assignee=None, labels=None): # O(n)
  """Edits an existing card and re-sorts it if the due date changes."""
  for list_name, cards in board.items():
    if list_name in ["Urgent", "history", "notifications"]:
      continue
    for index, card in enumerate(cards):
      if card["id"] == card_id:
        old_card_state = card.copy()
        if title: card["title"] = title
        if description: card["description"] = description
        if assignee: card["assignee"] = assignee
        if labels is not None: card["labels"] = labels
        if due:
          card["due date"] = due
          card["due_date_obj"] = parse_due_date(due)
          new_list_name = determine_urgency_list(card["due_date_obj"])
          if new_list_name != list_name:
            cards.pop(index)
            board[new_list_name].append(card)
        
        board["history"].append(("edit", card_id, old_card_state))
        board["notifications"].enqueue(("edit", f"Card ID {card_id} updated"))
        print("✏️ Card updated successfully.")
        return card
  print("❌ Card not found for editing.")
  return None

def remove_card(board, card_id): # O(n)
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for index, card in enumerate(cards):
      if card["id"] == card_id:
        removed_card = cards.pop(index)
        board["Urgent"] = [c for c in board["Urgent"] if c["id"] != card_id]
        
        board["history"].append(("remove", removed_card, list_name, index))
        board["notifications"].enqueue(("remove", f"Card '{removed_card['title']}' deleted"))
        print(f"🗑️ Card ID {card_id} removed from the board.")
        return removed_card
  print("❌ Card not found for removal.")
  return None

def flag_card_as_urgent(board, card_id):
  for list_name, cards in board.items():
    if list_name in ["Urgent", "history", "notifications"]:
      continue
    for card in cards:
      if card["id"] == card_id:
        if not any(c["id"] == card_id for c in board["Urgent"]):
          urgent_card = card.copy()
          board["Urgent"].append(urgent_card)
          board["history"].append(("flag_urgent", card_id))
          board["notifications"].enqueue(("flag", f"Card '{card['title']}' flagged as Urgent"))
          print(f"🔥 Card '{card['title']}' flagged and copied to Urgent list.")
          return urgent_card
        else:
          print("⚠️ Card is already in the Urgent list.")
          return None
  print("❌ Card not found.")
  return None

def remove_from_urgent(board, card_id):
  for index, card in enumerate(board["Urgent"]):
    if card["id"] == card_id:
      removed = board["Urgent"].pop(index)
      board["notifications"].enqueue(("unflag", f"Card '{removed['title']}' removed from Urgent list."))
      print(f"🗑️ Card '{removed['title']}' removed from Urgent list.")
      return removed
  print("❌ Card not found in Urgent list.")
  return None

def add_label_to_card(board, card_id, label): # O(n)
  found = False
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for card in cards:
      if card["id"] == card_id:
        if label not in card["labels"]:
          card["labels"].append(label)
          board["notifications"].enqueue(("label", f"Added label '{label}' to card ID {card_id}"))
          print(f"🏷️ Added label '{label}' to card ID {card_id}.")
        else:
          print(f"⚠️ Card already has the label '{label}'.")
        found = True
  if not found:
    print("❌ Card not found.")

def remove_label_from_card(board, card_id, label): # O(n)
  found = False
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for card in cards:
      if card["id"] == card_id:
        if label in card["labels"]:
          card["labels"].remove(label)
          board["notifications"].enqueue(("label", f"Removed label '{label}' from card ID {card_id}"))
          print(f"🗑️ Removed label '{label}' from card ID {card_id}.")
        else:
          print(f"⚠️ Label '{label}' not found on this card.")
        found = True
  if not found:
    print("❌ Card not found.")

def undo(board): # O(1) or O(n)
  """Undoes the last board action using the history stack."""
  if not board["history"]:
    print("Nothing to undo")
    return
  
  action = board["history"].pop()
  action_type = action[0]
  
  if action_type == "add":
    _, card, target_list = action
    board[target_list] = [c for c in board[target_list] if c["id"] != card["id"]]
    board["Urgent"] = [c for c in board["Urgent"] if c["id"] != card["id"]]
    board["notifications"].enqueue(("undo", f"Undone: Add card '{card['title']}'"))
    print(f"↩️ Undone addition of card '{card['title']}'.")
  elif action_type == "remove":
    _, card, original_list, original_index = action
    board[original_list].insert(original_index, card)
    board["notifications"].enqueue(("undo", f"Undone: Remove card '{card['title']}'"))
    print(f"↩️ Restored removed card '{card['title']}' back to {original_list}.")
  elif action_type == "flag_urgent":
    _, card_id = action
    board["Urgent"] = [c for c in board["Urgent"] if c["id"] != card_id]
    board["notifications"].enqueue(("undo", f"Undone: Flag card ID {card_id} urgent"))
    print(f"↩️ Undone urgent flag for card ID {card_id}.")
  elif action_type == "edit":
    _, card_id, old_state = action
    for list_name, cards in board.items():
      if list_name in ["Urgent", "history", "notifications"]:
        continue
      for index, card in enumerate(cards):
        if card["id"] == card_id:
          cards.pop(index)
          correct_list = determine_urgency_list(old_state["due_date_obj"])
          board[correct_list].append(old_state)
          board["notifications"].enqueue(("undo", f"Undone: Edit on card ID {card_id}"))
          print(f"↩️ Undone edit on card ID {card_id}.")
          return

def read_notifications(board):
  print("\n--- Notification Feed (Oldest First) ---")
  if board["notifications"].is_empty():
    print("No new notifications.")
    return
  
  while not board["notifications"].is_empty():
    notif = board["notifications"].dequeue()
    print(f"📢 [{notif[0].upper()}] {notif[1]}")
  print("----------------------------------------")

def search_by_title(board, text): # O(n)
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for card in cards:
      if card["title"].lower() == text.lower():
        print(f"🔍 Found in [{list_name}] -> ID: {card['id']} | Title: {card['title']} | Due: {card['due date']}")
        return (list_name, card)
  print("❌ No cards found with that title.")
  return None

def filter_by_assignee(board, name): # O(n)
  filtered_cards = []
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for card in cards:
      if card["assignee"].lower() == name.lower():
        filtered_cards.append((list_name, card))
  if not filtered_cards:
    print("❌ No cards found for this assignee.")
  else:
    print(f"\n--- Cards assigned to {name} ---")
    for list_name, card in filtered_cards:
      print(f"[{list_name}] ID {card['id']}: {card['title']} (Due: {card['due date']})")
  return filtered_cards

def filter_by_label(board, label): # O(n)
  filtered_cards = []
  for list_name, cards in board.items():
    if list_name in ["history", "notifications"]:
      continue
    for card in cards:
      if any(l.lower() == label.lower() for l in card["labels"]):
        filtered_cards.append((list_name, card))
  if not filtered_cards:
    print(f"❌ No cards found with label '{label}'.")
  else:
    print(f"\n--- Cards with Label: '{label}' ---")
    for list_name, card in filtered_cards:
      print(f"[{list_name}] ID {card['id']}: {card['title']} | Due: {card['due date']} | Labels: {card['labels']}")
  return filtered_cards

def get_id(card):
  return card["id"]

def cards_in_id_order(board): # O(nlogn)
  cards = []
  for list_name in ["Urgent", "1 Week", "1 Month", "Later"]:
    cards.extend(board[list_name])
  return sorted(cards, key=get_id)

def find_card_by_id(cards, card_id): # O(logn)
  if not cards or card_id > cards[-1]["id"]:
    return None
  low, high = 0, len(cards) - 1
  while low <= high:
    mid = (low + high) // 2
    if cards[mid]["id"] == card_id:
      return cards[mid]
    elif cards[mid]["id"] < card_id:
      low = mid + 1
    else:
      high = mid - 1
  return None

def sort_by_due(cards): # O(n^2)
  n = len(cards)
  for i in range(n - 1):
    for j in range(n - 1 - i):
      if cards[j]["due_date_obj"] > cards[j+1]["due_date_obj"]:
        cards[j], cards[j+1] = cards[j+1], cards[j]
  return cards

def display_board(board):
  print("\n================= COLLEGE APPLICATION BOARD =================")
  for tier in ["Urgent", "1 Week", "1 Month", "Later"]:
    cards = board[tier]
    print(f"\n📌 **{tier}** ({len(cards)} tasks):")
    if not cards:
      print("   (No tasks)")
    for card in cards:
      print(f"   - [ID: {card['id']}] {card['title']} | Due: {card['due date']} | Assignee: {card['assignee']} | Labels: {card['labels']}")
  print("\n===========================================================")

def main():
  board = create_board()

  while True:
    notif_count = board["notifications"].size()
    notif_label = f"Notifications ({notif_count} new)" if notif_count > 0 else "Notifications (0 new)"

    print("\n--- Menu ---")
    print("1. View Board")
    print("2. Add Card")
    print("3. Flag Card as Urgent")
    print("4. Remove Card from Urgent")
    print("5. Edit Card")
    print("6. Remove Card")
    print("7. Search Card by Title")
    print("8. Filter by Assignee")
    print("9. Add Label to Card")
    print("10. Remove Label from Card")
    print("11. Filter by Label")
    print(f"12. {notif_label}")
    print("13. Undo Last Change")
    print("14. Exit")
    
    choice = input("Select an option (1-14): ").strip()
    
    if choice == "1":
      display_board(board)
    elif choice == "2":
      title = input("Enter title: ")
      desc = input("Enter description: ")
      due = input("Enter due date (e.g., 'Nov 15'): ")
      assignee = input("Enter assignee: ")
      labels_input = input("Enter labels separated by commas (e.g., 'Harvard, Essay'): ")
      labels = [l.strip() for l in labels_input.split(",")] if labels_input else []
      add_card(board, title, desc, due, assignee, labels)
    elif choice == "3":
      try:
        card_id = int(input("Enter Card ID to flag as urgent: "))
        flag_card_as_urgent(board, card_id)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "4":
      try:
        card_id = int(input("Enter Card ID to remove from urgent list: "))
        remove_from_urgent(board, card_id)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "5":
      try:
        card_id = int(input("Enter Card ID to edit: "))
        title = input("New title (press Enter to skip): ").strip() or None
        desc = input("New description (press Enter to skip): ").strip() or None
        due = input("New due date e.g. 'Dec 01' (press Enter to skip): ").strip() or None
        assignee = input("New assignee (press Enter to skip): ").strip() or None
        labels_input = input("New labels separated by commas (press Enter to skip): ").strip()
        labels = [l.strip() for l in labels_input.split(",")] if labels_input else None
        edit_card(board, card_id, title, desc, due, assignee, labels)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "6":
      try:
        card_id = int(input("Enter Card ID to remove: "))
        remove_card(board, card_id)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "7":
      title = input("Enter exact title to search: ")
      search_by_title(board, title)
    elif choice == "8":
      assignee = input("Enter assignee name to filter: ")
      filter_by_assignee(board, assignee)
    elif choice == "9":
      try:
        card_id = int(input("Enter Card ID to add label to: "))
        label = input("Enter label to add (e.g., 'Yale' or 'Recommendation'): ").strip()
        if label:
          add_label_to_card(board, card_id, label)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "10":
      try:
        card_id = int(input("Enter Card ID to remove label from: "))
        label = input("Enter label to remove: ").strip()
        if label:
          remove_label_from_card(board, card_id, label)
      except ValueError:
        print("⚠️ Please enter a valid number ID.")
    elif choice == "11":
      label = input("Enter label to filter by (e.g., 'Stanford' or 'Essay'): ").strip()
      filter_by_label(board, label)
    elif choice == "12":
      read_notifications(board)
    elif choice == "13":
      undo(board)
    elif choice == "14":
      print("👋 Exiting app. Good luck with your college applications!")
      break
    else:
      print("❌ Invalid choice. Please enter a number between 1 and 14.")

if __name__ == "__main__":
  main()
