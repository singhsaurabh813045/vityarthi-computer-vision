### 1. Title Page

**Project Title:** ExpenseWise — A Smart CLI Expense Tracker  
**Course:** Computer Vision  
**Name:** Saurabh Singh 
**Reg No:** 23BAI11000  


---

### 2. Abstract

ExpenseWise is a command-line based personal expense tracking application designed primarily for college students who rely on fixed monthly allowances. The project focuses on solving a practical and recurring problem: untracked micro-spending that gradually leads to budget overruns. The application allows users to log expenses, categorize transactions, set a monthly budget, monitor spending progress, and generate summary reports with category-wise distribution and ASCII charts. Data is stored locally in a JSON file to keep the solution lightweight, offline-first, and privacy-friendly. The system includes validation, budget threshold alerts, CSV export, and robust handling of corrupt storage files. ExpenseWise demonstrates modular Python design, test-driven thinking, and practical software engineering.

---

### 3. Problem Statement

Managing personal finances is difficult for many students, especially those living away from home for the first time. Most students receive either a fixed monthly allowance from parents or a strictly limited stipend. While major expenses like rent and tuition are easy to notice, daily small transactions such as chai, snacks, auto fares, online delivery charges, and entertainment purchases are often ignored. Individually, these amounts look small. Collectively, however, they create substantial monthly outflow.

The target users for this project are college students who need a simple way to record day-to-day expenses without complicated setup. Existing finance apps often require sign-up, cloud sync, internet access, permissions, and many features that are unnecessary for basic student budgeting. For beginners, that complexity creates friction. As a result, users stop logging expenses after a few days.

This problem matters for three reasons. First, it affects financial discipline and awareness at an important stage of independent life. Second, overspending can create stress, dependence, and short-term debt cycles. Third, good tracking habits formed during college can significantly improve long-term financial behavior.

ExpenseWise is different from many existing tools because it intentionally focuses on simplicity and accessibility:
- No account creation
- No external database
- No internet dependency
- Local storage only
- Fast CLI interaction

The project’s core idea is not to replace full-scale finance software, but to provide a practical, low-friction system that students can realistically use every day.

---

### 4. Objectives

1. Build a lightweight command-line application to record daily expenses quickly.
2. Provide structured categorization of spending (Food, Transport, Entertainment, Shopping, Utilities, Other).
3. Enable monthly budget setting and alert users when spending reaches 80% and 100% thresholds.
4. Offer clear spending analytics including totals, category percentages, and average daily spend.
5. Ensure persistence using local JSON storage with corruption recovery.
6. Validate all user input to reduce runtime errors and improve reliability.

---

### 5. Methodology & Approach

The project was developed using a modular and iterative approach. Instead of writing one large script, the problem was split into smaller components with single responsibilities. This approach reduced complexity and made both debugging and testing easier.

#### Problem Decomposition

The original requirement was converted into functional blocks:
- Input collection and validation
- Expense data representation
- Data persistence
- Budget monitoring
- Filtering and reports
- User interaction loop

Breaking the system this way helped in designing clear interfaces between modules. For example, the storage layer does not know how menus work, and the CLI layer does not directly manipulate JSON internals.

#### Architecture Decisions

A modular architecture was selected with dedicated files:
- expense.py: expense entity model
- storage.py: JSON read/write and recovery
- tracker.py: add/delete/filter core operations
- budget.py: threshold logic
- report.py: analytics calculations
- utils.py: common validators and formatters
- main.py: menu flow and interaction

This separation of concerns improved maintainability. When a bug appeared in budget warnings, it could be fixed in one module without touching unrelated code.

#### Why Python and CLI

Python was selected because it supports rapid development, readable syntax, and strong standard library support for file handling and dates. For a course-oriented project, Python also provides an excellent balance between implementation speed and demonstration of software engineering principles.

The CLI interface was chosen over a GUI/web frontend for these reasons:
- faster development and debugging
- easier to run in lab systems and low-resource environments
- no frontend framework overhead
- direct demonstration of logic and validation patterns

#### Data Storage Approach and Trade-offs

JSON file storage was selected instead of SQLite to keep deployment friction minimal. JSON makes data human-readable and easy to inspect manually. It also avoids migration overhead and external tooling.

Trade-offs were acknowledged:
- JSON is not ideal for large-scale concurrent writes.
- It does not provide advanced querying like SQL.
- Manual schema discipline is required.

For the project scope (single user, local usage, moderate data size), JSON remains a suitable and practical choice.

#### User Interaction Design

The interaction flow uses a numbered menu loop that repeats until exit. Every action has explicit success/error feedback using plain text markers:
- [SUCCESS]
- [WARNING]
- [ALERT]
- [ERROR]

This keeps behavior predictable and avoids hidden state transitions. User mistakes such as invalid dates or menu values are caught early through validation and reported with actionable messages.

---

### 6. Implementation Details

#### Module Walkthrough

##### expense.py

The Expense model is implemented as a dataclass to reduce boilerplate and improve clarity. Fields include amount, category, description, and expense_date. Validation is performed in __post_init__ to enforce rules:
- amount must be positive
- category must be from predefined list
- description cannot be empty
- date must be a valid date object

It also provides serialization helpers (to_dict and from_dict) so storage and business logic remain decoupled from object internals.

##### tracker.py

ExpenseTracker is the main coordinator module. It stores in-memory expenses loaded from storage and provides operations:
- add_expense
- delete_expense_by_index
- list_expenses with filters
- current week and current month retrieval
- budget set/get and monthly status checks

This module centralizes business logic so the CLI remains thin.

##### budget.py

BudgetManager handles budget policy. It supports setting budget values and evaluating spending status. Threshold behavior is explicit:
- below 80%: OK
- 80% and above: WARNING
- 100% and above: ALERT

It returns a structured status object that includes level and message. This makes downstream display logic straightforward.

##### storage.py

StorageManager owns all JSON I/O behavior. It auto-creates data files when missing and preserves schema defaults. A key implementation detail is corruption handling:
- if JSON decode fails, the original file is renamed with timestamped backup
- a fresh default payload is initialized

This prevents full application failure due to a single malformed file and avoids silent data loss by backing up corrupt content.

##### report.py

ReportGenerator computes monthly analytics from raw expense records:
- total monthly spend
- category totals and percentages
- average daily spending
- budget difference (under/over)
- ASCII bar chart

The ASCII chart logic scales bars relative to the highest category amount, making comparisons readable in text-only terminals.

##### main.py

main.py contains the interactive loop and routes user selections to module functions. It handles user input prompts, catches validation/index errors, and renders formatted tables using tabulate.

CSV export is also integrated here as an operation that writes current month expenses to data/expenses_YYYY_MM.csv.

#### JSON Schema

The persisted schema is intentionally simple:

```json
{
  "expenses": [
    {
      "amount": 20.0,
      "category": "Food",
      "description": "Chai",
      "date": "2026-03-14"
    }
  ],
  "config": {
    "monthly_budget": 5000.0
  }
}
```

Design rationale:
- expenses list keeps records append-friendly
- config object allows extension of app settings later
- dates are stored as ISO strings for readability and parsing consistency

#### Input Validation Strategy

Validation is centralized in utility functions to avoid duplicated checks. Common validations include:
- numeric parsing for amount and budget
- positive value enforcement
- category membership checks
- date format parsing (YYYY-MM-DD)
- empty input checks for text fields
- menu range enforcement

Centralizing validation increased consistency and made testing easier.

#### Budget Warning Logic

Whenever a new expense is added, the app recalculates the current month total and compares it against the configured monthly budget. Rules:
- if total >= budget: [ALERT]
- else if total >= 80% of budget: [WARNING]
- else: [SUCCESS] within budget

This immediate feedback loop helps users correct behavior before the month ends.

---

### 7. Testing Strategy

Testing was performed using Python’s built-in unittest module. The strategy focused on business logic and edge cases because those affect reliability most.

#### What Was Tested and Why

1. Expense model validation:
- valid object creation
- negative amount rejection
- invalid category rejection
- empty description rejection
- serialization/deserialization correctness

2. Tracker operations:
- add increases count
- delete by index removes target
- invalid delete index raises error
- category filtering correctness
- date range filtering correctness

3. Budget thresholds:
- budget setting validation
- no-budget behavior
- 80% warning trigger
- 100% alert trigger
- below-threshold OK behavior

4. Storage behavior:
- automatic file creation
- persistence round-trip
- budget persistence
- corrupt JSON backup and reset behavior

5. Report calculations:
- monthly total correctness
- daily average correctness
- category percentage sanity
- under/over budget outcomes
- ASCII chart content presence

#### Test Types

- Unit tests for model and calculations
- Edge case tests for validation and thresholds
- I/O tests for storage with temporary files

#### Summary of Results

The final test suite contains more than 15 test cases and covers all core modules. Temporary file-backed tests isolate filesystem behavior without affecting real data files. The modular architecture made it possible to test logic independently from CLI prompts.

---

### 8. Challenges Faced

1. **Date parsing and filtering edge cases**  
   Initial date logic worked for valid input but failed in scenarios where start date was after end date. This caused confusing list results. I resolved it by enforcing date-order validation before filtering and by standardizing date format handling in utility functions.

2. **Schema design for both expenses and config**  
   Storing only expenses was easy, but adding budget settings required a stable schema with configuration support. I redesigned payload structure to include top-level config while preserving backward defaults. This made future settings extensible.

3. **Handling corrupt JSON safely**  
   A malformed file caused load failures. Direct overwrite risked losing potentially recoverable data. The solution was to create timestamped backup files before reinitializing default payload. This preserved user safety and improved fault tolerance.

4. **ASCII chart proportional scaling**  
   In early attempts, categories with small differences looked visually identical or too compressed. I changed scaling to normalize bars against maximum category spend and ensured minimum bar visibility for non-zero categories.

5. **Keeping CLI clean while adding features**  
   As features expanded (filters, report, export), main.py started becoming crowded. I resolved this by introducing helper functions per menu action and central validation functions, keeping the menu loop readable.

---

### 9. Key Learnings

1. **Modular design reduces debugging cost**  
   Separating storage, business logic, and UI made it easy to locate issues quickly. Bugs in one module did not force edits in unrelated parts.

2. **Validation is not optional in CLI tools**  
   Even simple applications receive unpredictable inputs. Centralized validation prevented crashes and made user feedback consistent.

3. **Separation of concerns improves testing quality**  
   Because logic was not tightly coupled to input/output prompts, unit tests could target pure behavior with minimal setup.

4. **File I/O error handling needs deliberate strategy**  
   Corrupt files, missing files, and invalid content are common in local storage systems. Defensive programming around JSON loading significantly increased reliability.

5. **Data schema planning matters early**  
   A thoughtful JSON structure from the beginning prevented migration issues later when budget config was added.

6. **Documentation should evolve with code**  
   Writing README and report in parallel with implementation made final submission much easier and reduced the chance of mismatch between documentation and actual behavior.

7. **Small UX details improve adoption**  
   Simple status markers and formatted tables made the CLI feel much more user-friendly. Good UX is not limited to graphical interfaces.

---

### 10. Results & Screenshots

Since this report is in Markdown, sample output blocks are provided to represent realistic execution.

#### Sample Add + Warning Flow

```text
Enter your choice (1-7): 4
Enter monthly budget amount: 500
[SUCCESS] Monthly budget set to ₹500.00

Enter your choice (1-7): 1
Enter amount: 150
Enter category: Entertainment
Enter description: Movie ticket
[SUCCESS] Expense added successfully.

Enter your choice (1-7): 1
Enter amount: 260
Enter category: Food
Enter description: Weekend dine out
[SUCCESS] Expense added successfully.
[WARNING] You have used 82.0% of your monthly budget.
```

#### Sample Expense View

```text
+---------+------------+---------------+------------------+----------+
|   Index | Date       | Category      | Description      | Amount   |
+=========+============+===============+==================+==========+
|       1 | 2026-03-10 | Entertainment | Movie ticket     | ₹150.00  |
+---------+------------+---------------+------------------+----------+
|       2 | 2026-03-12 | Food          | Weekend dine out | ₹260.00  |
+---------+------------+---------------+------------------+----------+
```

#### Sample Monthly Report Output

```text
===== Monthly Spending Report =====
Total spent this month: ₹410.00
Average daily spending: ₹29.29
Budget: ₹500.00
Budget comparison: Under budget by ₹90.00

Category Breakdown
+---------------+----------+--------+
| Category      | Amount   | Share  |
+===============+==========+========+
| Food          | ₹260.00  | 63.41% |
+---------------+----------+--------+
| Entertainment | ₹150.00  | 36.59% |
+---------------+----------+--------+

ASCII Chart
Food            | ############################## ₹260.00 (63.41%)
Entertainment   | #################              ₹150.00 (36.59%)
```

The output confirms that the system is understandable for users and effectively communicates both current position and spending trends.

---

### 11. Future Scope

1. **GUI/Desktop Interface**  
   A graphical version with dashboards can improve accessibility for non-technical users while reusing the same backend logic.

2. **Advanced Visual Analytics**  
   Integrating plotting libraries could provide line charts, trend views, and category heatmaps beyond ASCII charts.

3. **Multi-user Profiles**  
   Introducing profile-based data files would allow multiple students to use the same system on shared machines.

4. **Recurring Expense Templates**  
   Users could define recurring transactions (mess bill, subscriptions) and auto-log them monthly.

5. **Smart Suggestions**  
   Rule-based tips such as “Food spend is 20% higher than last month” could improve budgeting awareness.

---

### 12. Conclusion

ExpenseWise successfully demonstrates how a focused command-line application can solve a practical daily-life problem for students. By combining clear data modeling, robust file handling, validation, and modular architecture, the system remains simple to use while still providing meaningful financial insights. The project reinforced the importance of designing for reliability and maintainability from the beginning rather than treating them as afterthoughts. Implementing test coverage across model, storage, budget logic, and reporting made the system more trustworthy and easier to evolve. Overall, this project was a valuable exercise in applying course concepts to a realistic scenario and building a usable solution that can genuinely improve student budgeting discipline.

---

### 13. References

1. Python Documentation: https://docs.python.org/3/
2. Python dataclasses: https://docs.python.org/3/library/dataclasses.html
3. Python json module: https://docs.python.org/3/library/json.html
4. Python unittest module: https://docs.python.org/3/library/unittest.html
5. tabulate Documentation: https://pypi.org/project/tabulate/
6. PEP 8 Style Guide: https://peps.python.org/pep-0008/
