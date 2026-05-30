from datetime import datetime
import sys
import gc

class Task:
    def __init__(self, description, start_time, end_time):
        self.description = description
        self.start_time = start_time  # datetime object
        self.end_time = end_time      # datetime object
        self.completed = False

    def time_remaining(self):
        """Calculates seconds remaining until the deadline."""
        return (self.end_time - datetime.now()).total_seconds()


class AdvancedTodoList:
    def __init__(self):
        self.tasks = []

    def add_task(self, description, start_str, end_str):
        try:
            start_time = datetime.strptime(start_str, "%d.%m.%Y %H:%M")
            end_time = datetime.strptime(end_str, "%d.%m.%Y %H:%M")
            
            new_task = Task(description, start_time, end_time)
            self.tasks.append(new_task)
            print("\n[+] Task successfully added!")
            self.sort_tasks()
        except ValueError:
            print("\n[!] Error: Invalid date format! Use (DD.MM.YYYY HH:MM)")

    def sort_tasks(self):
        """Sorts tasks from shortest time remaining to longest. Completed tasks drop to the bottom."""
        self.tasks.sort(key=lambda x: (x.completed, x.time_remaining()))

    def view_screen(self):
        print("\n" + "="*50)
        print("MAIN SCREEN".center(50))
        print("="*50)
        
        # Simulating the isolated top-right Add button layout
        print(f"{'[+] Add New Task (Press 2)':>48}")
        print("-"*50)

        if not self.tasks:
            print("\n\n       Screen Empty - No tasks found.      \n\n")
            print("="*50)
            return

        for index, task in enumerate(self.tasks, start=1):
            status = "[DONE]" if task.completed else "[OPEN]"
            start_p = task.start_time.strftime("%d.%m.%Y %H:%M")
            end_p = task.end_time.strftime("%d.%m.%Y %H:%M")
            
            print(f"{index}. {task.description} {status}")
            print(f"   Start: {start_p} | End: {end_p}")
            
            if task.completed:
                print("   State: Locked (This task is complete and frozen)")
            else:
                print("   Actions: [Y] Mark Done  |  [G] Update  |  [S] Delete")
            print("-"*50)
        print("="*50)

    def update_task(self, index):
        if 0 <= index < len(self.tasks):
            task = self.tasks[index]
            if task.completed:
                print("\n[!] Cannot update a completed, locked task!")
                return

            print(f"\n--- UPDATE FORM (Previous inputs are stored natively below) ---")
            print(f"[Current Desc: {task.description}]")
            new_desc = input("New Description (Press Enter to keep current): ").strip() or task.description
            
            print(f"[Current Start: {task.start_time.strftime('%d.%m.%Y %H:%M')}]")
            new_start = input("New Start (DD.MM.YYYY HH:MM) (Press Enter to keep current): ").strip()
            
            print(f"[Current End: {task.end_time.strftime('%d.%m.%Y %H:%M')}]")
            new_end = input("New End (DD.MM.YYYY HH:MM) (Press Enter to keep current): ").strip()

            try:
                if new_start:
                    task.start_time = datetime.strptime(new_start, "%d.%m.%Y %H:%M")
                if new_end:
                    task.end_time = datetime.strptime(new_end, "%d.%m.%Y %H:%M")
                task.description = new_desc
                
                print("\n[Bottom Right: SAVE Button Pressed] -> Changes Saved Successfully!")
                self.sort_tasks()
            except ValueError:
                print("\n[!] Error: Invalid date format. Update aborted.")
        else:
            print("\n[!] Invalid task number.")

    def delete_task(self, index):
        if 0 <= index < len(self.tasks):
            task = self.tasks[index]
            confirm = input(f"Are you sure you want to delete '{task.description}'? (y/n): ").lower().strip()
            if confirm == 'y':
                self.tasks.pop(index)
                print("\n[-] Task removed successfully.")
            else:
                print("\n[-] Deletion canceled.")
        else:
            print("\n[!] Invalid task number.")

    def complete_task(self, index):
        if 0 <= index < len(self.tasks):
            if self.tasks[index].completed:
                print("\n[!] This task is already marked as done!")
            else:
                self.tasks[index].completed = True
                print(f"\n[✓] '{self.tasks[index].description}' marked as done and frozen!")
                self.sort_tasks()
        else:
            print("\n[!] Invalid task number.")

    def secure_exit(self):
        """Wipes internal lists and triggers explicit garbage collection for a secure shutdown."""
        print("\n[!] Initiating Secure Exit...")
        print("[*] Clearing active session tasks from volatile memory...")
        self.tasks.clear()
        
        print("[*] Forcing garbage collection routine...")
        gc.collect()
        
        print("[✓] Memory sanitized. Goodbye!")
        sys.exit(0)


def main():
    app = AdvancedTodoList()
    
    while True:
        app.view_screen()
        print("\n--- CONTROL MENU ---")
        print("1. Refresh Screen")
        print("2. [+] Add Task Form")
        print("3. [Y] Trigger Mark Done")
        print("4. [G] Trigger Update Form")
        print("5. [S] Trigger Delete Request")
        print("6. Secure Exit")
        
        choice = input("\nSelect an action number: ").strip()
        
        if choice == "1":
            continue
        elif choice == "2":
            print("\n--- ADD TASK FORM ---")
            desc = input("Task Description: ")
            start = input("Start Date & Time (e.g., 19.05.2026 22:00): ")
            end = input("End Date & Time (e.g., 20.05.2026 18:00): ")
            app.add_task(desc, start, end)
        elif choice == "3":
            if not app.tasks: print("[!] Add tasks first."); continue
            num = int(input("Enter task number to mark done: ")) - 1
            app.complete_task(num)
        elif choice == "4":
            if not app.tasks: print("[!] Add tasks first."); continue
            num = int(input("Enter task number to update: ")) - 1
            app.update_task(num)
        elif choice == "5":
            if not app.tasks: print("[!] Add tasks first."); continue
            num = int(input("Enter task number to delete: ")) - 1
            app.delete_task(num)
        elif choice == "6":
            app.secure_exit()
        else:
            print("[!] Invalid selection option!")

if __name__ == "__main__":
    main()