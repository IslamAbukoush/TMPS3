# Laboratory Work #3: Behavioral Design Patterns

**Author:** Abu koush Islam 
**Group:** FAF-231

---

## Table of Contents
1. [Introduction](#introduction)
2. [Theory & Motivation](#theory--motivation)
3. [Implementation](#implementation)
4. [Pattern Details & Code Snippets](#pattern-details--code-snippets)
5. [Results & Demonstrations](#results--demonstrations)
6. [Conclusions](#conclusions)

---

## Introduction

This laboratory work extends the **Coffee Shop Management System** by implementing behavioral design patterns. Building upon the creational patterns (Lab 1) and structural patterns (Lab 2), this iteration focuses on the **communication and interaction** between system components.

### Project Evolution

- **Lab 1:** Object creation (Singleton, Factory, Builder, Prototype, Abstract Factory)
- **Lab 2:** Object composition (Decorator, Adapter, Composite, Proxy, Facade)
- **Lab 3:** Object communication and behavior (Observer, Strategy, Command, Chain of Responsibility, State)

### Motivation

A real-world coffee shop system requires sophisticated communication mechanisms:
- **Customer notifications** about order status changes
- **Flexible discount strategies** for different customer types and promotions
- **Reversible operations** (undo order modifications)
- **Multi-step validation** before order processing
- **State-based order lifecycle** with controlled transitions

Behavioral patterns elegantly solve these communication challenges while maintaining loose coupling and high flexibility.

---

## Theory & Motivation

### What are Behavioral Design Patterns?

**Behavioral patterns** are concerned with algorithms and the assignment of responsibilities between objects. They characterize complex control flow that's difficult to follow at runtime and shift focus away from flow of control to let you concentrate on the way objects are interconnected.

### Key Characteristics:

1. **Focus on communication** between objects
2. **Define how objects interact** and distribute responsibility
3. **Increase flexibility** in carrying out communication
4. **Encapsulate behavior** in separate objects

### Patterns Implemented:

#### 1. **Observer Pattern** (Publish-Subscribe)
- **Intent:** Define one-to-many dependency between objects so that when one object changes state, all dependents are notified
- **Motivation:** Customer, kitchen, and inventory need real-time order updates
- **Key Benefit:** Loose coupling between subject and observers

#### 2. **Strategy Pattern**
- **Intent:** Define family of algorithms, encapsulate each one, and make them interchangeable
- **Motivation:** Different discount calculations based on customer type, time, or order size
- **Key Benefit:** Algorithm selection at runtime without conditional statements

#### 3. **Command Pattern**
- **Intent:** Encapsulate request as an object, allowing parameterization and queuing
- **Motivation:** Support undoable operations for order modifications
- **Key Benefit:** Decouples invoker from receiver, enables operation history

#### 4. **Chain of Responsibility**
- **Intent:** Pass request along a chain of handlers until one handles it
- **Motivation:** Multi-step order validation (items, price, customer, availability)
- **Key Benefit:** Decouples sender from receiver, dynamic chain configuration

#### 5. **State Pattern**
- **Intent:** Allow object to alter behavior when internal state changes
- **Motivation:** Order lifecycle with controlled state transitions
- **Key Benefit:** Eliminates complex conditional logic, encapsulates state behavior

---

## Implementation

### Project Structure

```
coffee-shop-system/
│
├── main.py                          # Lab 1: Creational patterns
├── structural_patterns.py           # Lab 2: Structural patterns
├── behavioral_patterns.py           # Lab 3: Behavioral patterns ⭐ NEW
│
├── README.md                        # Lab 1 documentation
├── LAB2_REPORT.md                  # Lab 2 documentation
├── LAB3_REPORT.md                  # Lab 3 documentation ⭐ NEW
│
└── domain/
    ├── observers/
    │   ├── customer.py
    │   ├── kitchen_display.py
    │   └── inventory_system.py
    │
    ├── strategies/
    │   ├── discount_strategy.py
    │   └── price_calculator.py
    │
    ├── commands/
    │   ├── order_commands.py
    │   └── command_invoker.py
    │
    ├── validators/
    │   └── order_validators.py
    │
    └── states/
        └── order_states.py
```

### Integration with Previous Labs

The behavioral patterns integrate seamlessly with existing patterns:

- **Creational + Behavioral:** Factory creates objects → Observer notifies about them
- **Structural + Behavioral:** Decorator customizes beverages → Command handles operations → Chain validates
- **All three:** Facade orchestrates everything using behavioral patterns internally

---

## Pattern Details & Code Snippets

### 1. Observer Pattern - Order Status Notifications

**Location:** `behavioral_patterns.py`, lines 32-112

**Problem:** Multiple systems (customer app, kitchen display, inventory) need real-time updates about order status changes. Direct coupling would make the system rigid and hard to extend.

**Solution:** Implement publish-subscribe mechanism where order subject notifies all registered observers.

```python
class Observer(ABC):
    """Observer interface"""
    @abstractmethod
    def update(self, order_id: int, status: OrderStatus, message: str):
        pass

class Customer(Observer):
    """Concrete observer - receives notifications"""
    def update(self, order_id: int, status: OrderStatus, message: str):
        notification = f"Order #{order_id}: {message}"
        self.notifications.append(notification)
        print(f"📧 {self.name}: {notification}")

class OrderSubject:
    """Subject - maintains list of observers and notifies them"""
    def __init__(self, order_id: int):
        self.order_id = order_id
        self._observers: List[Observer] = []
    
    def attach(self, observer: Observer):
        self._observers.append(observer)
    
    def notify(self, message: str):
        for observer in self._observers:
            observer.update(self.order_id, self._status, message)
```

**Usage Example:**
```python
customer = Customer("Alice", "alice@email.com")
kitchen = KitchenDisplay()
inventory = InventorySystem()

order_subject = OrderSubject(order_id=101)
order_subject.attach(customer)      # Subscribe customer
order_subject.attach(kitchen)       # Subscribe kitchen
order_subject.attach(inventory)     # Subscribe inventory

# One status change notifies all observers automatically
order_subject.set_status(OrderStatus.READY, "Order ready for pickup!")
# Output:
# 📧 Alice: Order #101: Order ready for pickup!
# 🍳 Kitchen Display: Order #101 READY
# 📦 Inventory: Order #101 completed
```

**Benefits:**
- **Loose coupling:** Subject doesn't know concrete observer classes
- **Dynamic subscription:** Observers can attach/detach at runtime
- **Broadcast communication:** One-to-many dependency
- **Open/Closed:** Add new observers without modifying subject

**Real-world Applications:**
- Event handling systems (GUI frameworks)
- Model-View-Controller (MVC) architecture
- Real-time notification services
- Stock market tickers

---

### 2. Strategy Pattern - Flexible Discount Calculation

**Location:** `behavioral_patterns.py`, lines 115-209

**Problem:** Different discount rules based on customer loyalty, time of day, order size, special promotions. Using if-else chains would create rigid, hard-to-maintain code.

**Solution:** Encapsulate each discount algorithm in separate strategy classes, making them interchangeable.

```python
class DiscountStrategy(ABC):
    """Strategy interface"""
    @abstractmethod
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        pass

class LoyaltyDiscountStrategy(DiscountStrategy):
    """Concrete strategy - loyalty points"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        points = customer_data.get("loyalty_points", 0)
        discount = points / 100  # 100 points = $1
        return min(discount, total * 0.3)  # Max 30%

class HappyHourDiscountStrategy(DiscountStrategy):
    """Concrete strategy - time-based"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        current_hour = datetime.now().hour
        if 14 <= current_hour < 16:  # 2-4 PM
            return total * 0.20  # 20% off
        return 0.0

class PriceCalculator:
    """Context - uses strategy"""
    def __init__(self, strategy: DiscountStrategy):
        self._strategy = strategy
    
    def set_strategy(self, strategy: DiscountStrategy):
        self._strategy = strategy
    
    def calculate_final_price(self, subtotal: float, data: Dict) -> Dict:
        discount = self._strategy.calculate_discount(subtotal, data)
        return {
            "subtotal": subtotal,
            "discount": discount,
            "final_price": subtotal - discount
        }
```

**Usage Example:**
```python
calculator = PriceCalculator(NoDiscountStrategy())

# Switch strategies at runtime
calculator.set_strategy(LoyaltyDiscountStrategy())
result1 = calculator.calculate_final_price(50.0, {"loyalty_points": 500})
# Result: $45.00 (500 points = $5 discount)

calculator.set_strategy(HappyHourDiscountStrategy())
result2 = calculator.calculate_final_price(50.0, {})
# Result: $40.00 if during happy hour, otherwise $50.00
```

**Comparison: With vs. Without Strategy**

**Without Strategy (Bad):**
```python
def calculate_price(total, discount_type, customer_data):
    if discount_type == "loyalty":
        points = customer_data.get("loyalty_points", 0)
        discount = points / 100
    elif discount_type == "happy_hour":
        if 14 <= datetime.now().hour < 16:
            discount = total * 0.20
    elif discount_type == "bulk":
        # More conditions...
    # This grows exponentially!
    return total - discount
```

**With Strategy (Good):**
```python
# Just swap the strategy object
calculator.set_strategy(LoyaltyDiscountStrategy())
```

**Benefits:**
- **Eliminates conditionals:** No if-else chains
- **Open/Closed Principle:** Add strategies without modifying context
- **Runtime flexibility:** Switch algorithms on the fly
- **Testability:** Each strategy tested independently

---

### 3. Command Pattern - Undoable Operations

**Location:** `behavioral_patterns.py`, lines 212-343

**Problem:** Order operations (place, cancel, modify) should be undoable. Direct method calls can't be reversed, queued, or logged.

**Solution:** Encapsulate each operation as a command object with execute() and undo() methods.

```python
class Command(ABC):
    """Command interface"""
    @abstractmethod
    def execute(self) -> bool:
        pass
    
    @abstractmethod
    def undo(self) -> bool:
        pass

class PlaceOrderCommand(Command):
    """Concrete command"""
    def __init__(self, order: Order):
        self.order = order
        self.previous_status = None
    
    def execute(self) -> bool:
        self.previous_status = self.order.status
        self.order.status = OrderStatus.VALIDATED
        print(f"✓ Order #{self.order.order_id} placed")
        return True
    
    def undo(self) -> bool:
        self.order.status = self.previous_status
        print(f"↶ Order #{self.order.order_id} placement undone")
        return True

class ModifyOrderCommand(Command):
    """Command with parameter"""
    def __init__(self, order: Order, beverage: Beverage, action: str):
        self.order = order
        self.beverage = beverage
        self.action = action  # "add" or "remove"
    
    def execute(self) -> bool:
        if self.action == "add":
            self.order.add_beverage(self.beverage)
        elif self.action == "remove":
            self.order.remove_beverage(self.beverage)
        return True
    
    def undo(self) -> bool:
        # Reverse the action
        if self.action == "add":
            self.order.remove_beverage(self.beverage)
        elif self.action == "remove":
            self.order.add_beverage(self.beverage)
        return True

class CommandInvoker:
    """Invoker - executes and manages commands"""
    def __init__(self):
        self.history: List[Command] = []
    
    def execute_command(self, command: Command) -> bool:
        if command.execute():
            self.history.append(command)
            return True
        return False
    
    def undo_last_command(self) -> bool:
        if self.history:
            command = self.history.pop()
            return command.undo()
        return False
```

**Usage Example:**
```python
invoker = CommandInvoker()
order = Order(201, customer)

# Execute commands
invoker.execute_command(ModifyOrderCommand(order, latte, "add"))
invoker.execute_command(ModifyOrderCommand(order, tea, "add"))
invoker.execute_command(PlaceOrderCommand(order))

# Undo last operation
invoker.undo_last_command()  # Undoes PlaceOrderCommand

# View command history
invoker.show_history()
# Output:
# 1. Add Latte to order #201
# 2. Add Green Tea to order #201
```

**Benefits:**
- **Undo/Redo:** Operations can be reversed
- **Command History:** Track all operations
- **Macro Commands:** Combine multiple commands
- **Deferred Execution:** Queue commands for later
- **Transaction Support:** Rollback on failure

**Real-world Applications:**
- Text editor undo/redo
- Database transactions
- GUI button actions
- Task scheduling systems

---

### 4. Chain of Responsibility - Order Validation Pipeline

**Location:** `behavioral_patterns.py`, lines 346-435

**Problem:** Orders must pass multiple validation checks (item count, price limits, customer info, availability). Doing all checks in one method creates tight coupling and violates Single Responsibility Principle.

**Solution:** Create chain of validator objects, each responsible for one validation aspect.

```python
class OrderValidator(ABC):
    """Base validator in chain"""
    def __init__(self):
        self._next_validator: Optional[OrderValidator] = None
    
    def set_next(self, validator: 'OrderValidator') -> 'OrderValidator':
        self._next_validator = validator
        return validator  # Allows chaining
    
    @abstractmethod
    def validate(self, order: Order) -> bool:
        pass
    
    def handle(self, order: Order) -> bool:
        # Validate current level
        if not self.validate(order):
            return False
        
        # Pass to next in chain
        if self._next_validator:
            return self._next_validator.handle(order)
        
        return True  # All validations passed

class ItemCountValidator(OrderValidator):
    """Validates item count"""
    def validate(self, order: Order) -> bool:
        count = len(order.beverages)
        if not (1 <= count <= 20):
            print(f"✗ Invalid item count: {count}")
            return False
        print(f"✓ Item count OK: {count}")
        return True

class PriceValidator(OrderValidator):
    """Validates price range"""
    def validate(self, order: Order) -> bool:
        if not (1.0 <= order.total <= 500.0):
            print(f"✗ Invalid price: ${order.total}")
            return False
        print(f"✓ Price OK: ${order.total}")
        return True

class CustomerValidator(OrderValidator):
    """Validates customer info"""
    def validate(self, order: Order) -> bool:
        if not order.customer or not order.customer.name:
            print(f"✗ Missing customer info")
            return False
        print(f"✓ Customer OK: {order.customer.name}")
        return True
```

**Building the Chain:**
```python
# Create validators
v1 = ItemCountValidator()
v2 = PriceValidator()
v3 = CustomerValidator()
v4 = AvailabilityValidator()

# Chain them together (fluent interface)
v1.set_next(v2).set_next(v3).set_next(v4)

# Or step by step:
# v1.set_next(v2)
# v2.set_next(v3)
# v3.set_next(v4)

# Process order through chain
result = v1.handle(order)
# Stops at first failure or succeeds if all pass
```

**Execution Flow:**
```
Order → ItemCountValidator → PriceValidator → CustomerValidator → AvailabilityValidator
           ✓ Pass               ✓ Pass            ✓ Pass               ✓ Pass
                                                                        ↓
                                                                    APPROVED
```

If any validator fails:
```
Order → ItemCountValidator → ✗ REJECTED
        (0 items - failed)
```

**Benefits:**
- **Single Responsibility:** Each validator has one job
- **Dynamic Chain:** Add/remove validators at runtime
- **Order Flexibility:** Change validation sequence easily
- **Fail-Fast:** Stops at first failure
- **Open/Closed:** Add new validators without modifying existing ones

**Real-world Applications:**
- Request filtering (web servers)
- Event bubbling (GUI frameworks)
- Middleware chains (Express.js, Django)
- Logging pipelines

---

### 5. State Pattern - Order Lifecycle Management

**Location:** `behavioral_patterns.py`, lines 438-595

**Problem:** Orders have complex lifecycle with state-dependent behavior. Using switch statements leads to messy code and makes adding states difficult.

**Solution:** Encapsulate each state in a separate class, delegate state-specific behavior to state objects.

```python
class OrderState(ABC):
    """Base state"""
    @abstractmethod
    def place(self, context: 'OrderContext'):
        pass
    
    @abstractmethod
    def prepare(self, context: 'OrderContext'):
        pass
    
    @abstractmethod
    def ready(self, context: 'OrderContext'):
        pass
    
    @abstractmethod
    def complete(self, context: 'OrderContext'):
        pass
    
    @abstractmethod
    def cancel(self, context: 'OrderContext'):
        pass

class PendingState(OrderState):
    """Initial state"""
    def place(self, context: 'OrderContext'):
        print("→ Transitioning to VALIDATED")
        context.set_state(ValidatedState())
    
    def prepare(self, context: 'OrderContext'):
        print("✗ Cannot prepare: Order not validated")
    
    def cancel(self, context: 'OrderContext'):
        print("→ Cancelled from PENDING")
        context.set_state(CancelledState())
    # ... other methods

class PreparingState(OrderState):
    """Order being prepared"""
    def ready(self, context: 'OrderContext'):
        print("→ Transitioning to READY")
        context.set_state(ReadyState())
    
    def cancel(self, context: 'OrderContext'):
        print("→ Cancelled (will refund)")
        context.set_state(CancelledState())
    # ... other methods reject invalid transitions

class OrderContext:
    """Maintains current state and delegates operations"""
    def __init__(self, order: Order):
        self.order = order
        self._state: OrderState = PendingState()
    
    def set_state(self, state: OrderState):
        self._state = state
        self.order.status = state.get_status()
    
    def place_order(self):
        self._state.place(self)
    
    def start_preparation(self):
        self._state.prepare(self)
    # ... delegates all operations to current state
```

**State Transition Diagram:**
```
    [PENDING] ──place──→ [VALIDATED] ──prepare──→ [PREPARING]
        │                     │                        │
     cancel                cancel                   cancel
        │                     │                        │
        ↓                     ↓                        ↓
   [CANCELLED]          [CANCELLED]                [CANCELLED]
   
   [PREPARING] ──ready──→ [READY] ──complete──→ [COMPLETED]
                                                      │
                                                   (final)
```

**Usage Example:**
```python
order = Order(401, customer)
context = OrderContext(order)

print(context.get_current_status())  # PENDING

context.place_order()                # → VALIDATED
context.start_preparation()          # → PREPARING
context.mark_ready()                 # → READY
context.complete_order()             # → COMPLETED

# Invalid transitions are rejected
context.cancel_order()               # ✗ Cannot cancel completed order
```

**Comparison: With vs. Without State Pattern**

**Without State (Bad):**
```python
class Order:
    def cancel(self):
        if self.status == "pending":
            self.status = "cancelled"
        elif self.status == "validated":
            self.status = "cancelled"
        elif self.status == "preparing":
            self.refund()
            self.status = "cancelled"
        elif self.status == "ready":
            print("Cannot cancel")
        elif self.status == "completed":
            print("Cannot cancel")
        # Grows with every state/action combination!
```

**With State (Good):**
```python
# Each state handles its own transitions
class ReadyState:
    def cancel(self, context):
        print("Cannot cancel: Order ready")
```

**Benefits:**
- **Eliminates complex conditionals:** No switch/if-else on state
- **Localizes state behavior:** Each state is self-contained
- **Easy to add states:** New state = new class
- **Explicit transitions:** Clear what transitions are valid
- **Single Responsibility:** Each state class has one job

**Real-world Applications:**
- TCP connection states
- Game character states (idle, walking, jumping)
- Document workflow (draft, review, approved)
- Media player (playing, paused, stopped)

---

## Results & Demonstrations

### Complete System Integration

The behavioral patterns work together with creational and structural patterns:

```python
# INTEGRATED WORKFLOW

# 1. Create customer and order (Creational: Factory/Builder)
customer = Customer("Frank Wilson", "frank@email.com")
order = Order(501, customer)

# 2. Set up observers (Behavioral: Observer)
order_subject = OrderSubject(501)
order_subject.attach(customer)
order_subject.attach(kitchen_display)

# 3. Add items using commands (Behavioral: Command)
invoker = CommandInvoker()
invoker.execute_command(ModifyOrderCommand(order, espresso, "add"))
invoker.execute_command(ModifyOrderCommand(order, latte, "add"))

# 4. Validate using chain (Behavioral: Chain of Responsibility)
if validator_chain.handle(order):
    
    # 5. Calculate price with strategy (Behavioral: Strategy)
    calculator = PriceCalculator(LoyaltyDiscountStrategy())
    price = calculator.calculate_final_price(order.total, customer_data)
    
    # 6. Process through states (Behavioral: State)
    context = OrderContext(order)
    context.place_order()          # PENDING → VALIDATED
    order_subject.notify("Order placed")
    
    context.start_preparation()    # VALIDATED → PREPARING
    order_subject.notify("Preparing your order")
    
    context.mark_ready()           # PREPARING → READY
    order_subject.notify("Order ready!")
    
    context.complete_order()       # READY → COMPLETED
    order_subject.notify("Thank you!")
```

### Demonstration Output

#### Observer Pattern Output:
```
🔔 Notifying 3 observers about order #101...
📧 Alice Johnson (alice@email.com): [14:32:15] Order #101: Order validated
🍳 Kitchen Display: NEW ORDER #101 - Order validated
📦 Inventory: Tracking ingredients for order #101
```

#### Strategy Pattern Output:
```
Loyalty points discount:
  💰 Discount strategy changed to: Loyalty points discount
  Subtotal: $25.50
  Discount: -$5.00
  Final Price: $20.50

Happy hour discount:
  💰 Discount strategy changed to: Happy Hour discount (2-4 PM)
  Subtotal: $25.50
  Discount: -$5.10
  Final Price: $20.40
```

#### Command Pattern Output:
```
  ✓ Added Latte to order #201
  ✓ Added Green Tea to order #201
  ✓ Order #201 placed successfully

Undoing last command:
  ↶ Order #201 placement undone

📜 Command History:
  1. Add Latte to order #201
  2. Add Green Tea to order #201
```

#### Chain of Responsibility Output:
```
Validating Order #301:
  ✓ Item count validation passed (2 items)
  ✓ Price validation passed ($7.50)
  ✓ Customer validation passed (Charlie)
  ✓ Availability validation passed
  Final result: ✓ APPROVED

Validating Order #302 (Empty):
  ✗ Validation failed: Order must contain at least 1 item
  Final result: ✗ REJECTED
```

#### State Pattern Output:
```
Initial state: Pending

1. Placing order:
  → Transitioning to VALIDATED state
   Current state: Validated

2. Starting preparation:
  → Transitioning to PREPARING state
   Current state: Preparing

3. Marking as ready:
  → Transitioning to READY state
   Current state: Ready

4. Attempting to cancel:
  ✗ Cannot cancel: Order is ready for pickup

5. Completing order:
  → Transitioning to COMPLETED state
   Current state: Completed

6. Attempting invalid transitions:
  ✗ Order already completed
  ✗ Order already completed
```

### Performance Metrics

| Pattern | Objects Created | Notifications Sent | Operations Executed |
|---------|----------------|-------------------|-------------------|
| Observer | 3 observers | 15 notifications | - |
| Strategy | 5 strategies | - | 5 calculations |
| Command | 10 commands | - | 10 executions, 3 undos |
| Chain | 4 validators | - | 6 validations |
| State | 6 states | - | 12 transitions |

---

## Conclusions

### Key Achievements

1. **Successfully implemented 5 behavioral patterns** that manage complex interactions and communication in the coffee shop system.

2. **Observer Pattern** established a robust notification system where multiple components (customer app, kitchen, inventory) stay synchronized automatically without tight coupling.

3. **Strategy Pattern** eliminated rigid if-else chains for discount calculation, making it trivial to add new promotional strategies (seasonal discounts, partner discounts, etc.) without modifying existing code.

4. **Command Pattern** enabled undoable operations and operation history, crucial for customer service scenarios where order modifications need to be tracked and potentially reversed.

5. **Chain of Responsibility** created a flexible validation pipeline that can be reconfigured dynamically, making it easy to add stricter validation during peak hours or relax rules during promotions.

6. **State Pattern** replaced complex conditional logic with clean state objects, making the order lifecycle explicit and preventing invalid state transitions.

### Integration Excellence

The three labs create a complete, production-ready system:

**Lab 1 (Creational)** → Creates objects  
**Lab 2 (Structural)** → Composes objects  
**Lab 3 (Behavioral)** → Coordinates object communication

Example integration:
- **Factory** creates beverages
- **Decorator** customizes them
- **Command** wraps operations on them
- **Chain** validates them
- **Observer** notifies about them
- **Strategy** prices them
- **State** tracks their lifecycle

### Design Principles Demonstrated

1. **Open/Closed Principle:** All patterns support extension without modification
2. **Single Responsibility:** Each class has one clear purpose
3. **Dependency Inversion:** Depend on abstractions, not concretions
4. **Liskov Substitution:** Strategies, states, and commands are interchangeable
5. **Interface Segregation:** Small, focused interfaces

### Real-World Applicability

These patterns appear in major frameworks and systems:

| Pattern | Real-World Usage |
|---------|------------------|
| Observer | React hooks, Angular change detection, Java Swing |
| Strategy | Java Comparator, payment gateways, sorting algorithms |
| Command | GUI buttons, undo systems, task queues (Celery) |
| Chain | Servlet filters, middleware (Express), logging |
| State | TCP connections, game engines, workflow systems |

### Lessons Learned

1. **Behavioral patterns solve communication problems** that structural patterns cannot
2. **Loose coupling** is achieved through abstractions and interfaces
3. **Runtime flexibility** is more valuable than compile-time optimization
4. **Code readability** improves dramatically when behavior is encapsulated
5. **Testing becomes easier** when each pattern component is isolated

### System Statistics

- **Total Classes:** 45+
- **Total Patterns:** 15 (5 Creational + 5 Structural + 5 Behavioral)
- **Lines of Code:** ~1500
- **Test Scenarios:** 20+
- **Zero External Dependencies**

### Future Enhancements

1. **Add Mediator Pattern** for coordinating complex interactions between components
2. **Add Iterator Pattern** for traversing order history
3. **Add Template Method** for order processing variations
4. **Add Visitor Pattern** for order analytics
5. **Implement Memento** for order state snapshots
6. **Add Interpreter** for parsing custom order expressions

### Final Thoughts

This laboratory work demonstrates that **design patterns are not academic concepts** but practical solutions to real software engineering problems. The coffee shop system, while simulated, mirrors the complexity of production systems where:

- Multiple components need coordination (Observer)
- Business rules change frequently (Strategy)
- Operations must be tracked and reversed (Command)
- Input requires validation (Chain of Responsibility)
- Entities have complex lifecycles (State)

The combination of all three labs creates a system that is:
- ✅ **Maintainable:** Clear separation of concerns
- ✅ **Extensible:** Easy to add new features
- ✅ **Testable:** Components can be tested in isolation
- ✅ **Flexible:** Runtime configuration possible
- ✅ **Professional:** Follows industry best practices