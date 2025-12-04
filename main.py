"""
Coffee Shop Management System - Behavioral Design Patterns
Demonstrates 5 Behavioral Design Patterns:
1. Observer - Order Status Notifications
2. Strategy - Discount Calculation Strategies
3. Command - Order Operations (Place, Cancel, Modify)
4. Chain of Responsibility - Order Validation Pipeline
5. State - Order State Machine
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable
from datetime import datetime
from enum import Enum
import copy

# ============= DOMAIN MODELS =============
class BeverageSize(Enum):
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"


class OrderStatus(Enum):
    PENDING = "Pending"
    VALIDATED = "Validated"
    PREPARING = "Preparing"
    READY = "Ready"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class Beverage:
    """Simple beverage model"""
    def __init__(self, name: str, price: float, size: BeverageSize = BeverageSize.MEDIUM):
        self.name = name
        self.price = price
        self.size = size
    
    def get_description(self) -> str:
        return f"{self.size.value} {self.name}"
    
    def get_cost(self) -> float:
        return self.price


# ============= PATTERN 1: OBSERVER =============
class Observer(ABC):
    """Observer interface for order notifications"""
    @abstractmethod
    def update(self, order_id: int, status: OrderStatus, message: str):
        pass


class Customer(Observer):
    """Customer receives order notifications"""
    def __init__(self, name: str, email: str):
        self.name = name
        self.email = email
        self.notifications: List[str] = []
    
    def update(self, order_id: int, status: OrderStatus, message: str):
        notification = f"[{datetime.now().strftime('%H:%M:%S')}] Order #{order_id}: {message}"
        self.notifications.append(notification)
        print(f"📧 {self.name} ({self.email}): {notification}")


class KitchenDisplay(Observer):
    """Kitchen display system receives order updates"""
    def __init__(self):
        self.active_orders: List[int] = []
    
    def update(self, order_id: int, status: OrderStatus, message: str):
        if status == OrderStatus.VALIDATED:
            self.active_orders.append(order_id)
            print(f"🍳 Kitchen Display: NEW ORDER #{order_id} - {message}")
        elif status == OrderStatus.READY:
            if order_id in self.active_orders:
                self.active_orders.remove(order_id)
            print(f"✅ Kitchen Display: ORDER #{order_id} READY - {message}")
        else:
            print(f"🍳 Kitchen Display: Order #{order_id} status: {status.value}")


class InventorySystem(Observer):
    """Inventory system tracks ingredient usage"""
    def __init__(self):
        self.order_count = 0
        self.items_prepared: List[str] = []
    
    def update(self, order_id: int, status: OrderStatus, message: str):
        if status == OrderStatus.PREPARING:
            self.order_count += 1
            print(f"📦 Inventory: Tracking ingredients for order #{order_id}")
        elif status == OrderStatus.COMPLETED:
            print(f"📦 Inventory: Order #{order_id} completed. Total orders today: {self.order_count}")


class OrderSubject:
    """Subject that notifies observers about order changes"""
    def __init__(self, order_id: int):
        self.order_id = order_id
        self._observers: List[Observer] = []
        self._status: OrderStatus = OrderStatus.PENDING
    
    def attach(self, observer: Observer):
        if observer not in self._observers:
            self._observers.append(observer)
            print(f"  ✓ Observer attached to order #{self.order_id}")
    
    def detach(self, observer: Observer):
        self._observers.remove(observer)
    
    def notify(self, message: str):
        print(f"\n🔔 Notifying {len(self._observers)} observers about order #{self.order_id}...")
        for observer in self._observers:
            observer.update(self.order_id, self._status, message)
    
    def set_status(self, status: OrderStatus, message: str = ""):
        self._status = status
        if not message:
            message = f"Status changed to {status.value}"
        self.notify(message)


# ============= PATTERN 2: STRATEGY =============
class DiscountStrategy(ABC):
    """Strategy interface for discount calculation"""
    @abstractmethod
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        pass


class NoDiscountStrategy(DiscountStrategy):
    """No discount applied"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        return 0.0
    
    def get_description(self) -> str:
        return "No discount"


class PercentageDiscountStrategy(DiscountStrategy):
    """Percentage-based discount"""
    def __init__(self, percentage: float):
        self.percentage = percentage
    
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        return total * (self.percentage / 100)
    
    def get_description(self) -> str:
        return f"{self.percentage}% discount"


class LoyaltyDiscountStrategy(DiscountStrategy):
    """Discount based on loyalty points"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        points = customer_data.get("loyalty_points", 0)
        # Every 100 points = $1 discount
        discount = points / 100
        return min(discount, total * 0.3)  # Max 30% discount
    
    def get_description(self) -> str:
        return "Loyalty points discount"


class BulkOrderDiscountStrategy(DiscountStrategy):
    """Discount for large orders"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        item_count = customer_data.get("item_count", 0)
        if item_count >= 5:
            return total * 0.15  # 15% off for 5+ items
        elif item_count >= 3:
            return total * 0.10  # 10% off for 3+ items
        return 0.0
    
    def get_description(self) -> str:
        return "Bulk order discount"


class HappyHourDiscountStrategy(DiscountStrategy):
    """Time-based discount"""
    def calculate_discount(self, total: float, customer_data: Dict) -> float:
        current_hour = datetime.now().hour
        # Happy hour: 2-4 PM = 20% off
        if 14 <= current_hour < 16:
            return total * 0.20
        return 0.0
    
    def get_description(self) -> str:
        return "Happy Hour discount (2-4 PM)"


class PriceCalculator:
    """Context class using strategy pattern"""
    def __init__(self, strategy: DiscountStrategy = None):
        self._strategy = strategy or NoDiscountStrategy()
    
    def set_strategy(self, strategy: DiscountStrategy):
        self._strategy = strategy
        print(f"  💰 Discount strategy changed to: {strategy.get_description()}")
    
    def calculate_final_price(self, subtotal: float, customer_data: Dict) -> Dict[str, float]:
        discount = self._strategy.calculate_discount(subtotal, customer_data)
        final_price = subtotal - discount
        
        return {
            "subtotal": subtotal,
            "discount": discount,
            "final_price": final_price,
            "strategy": self._strategy.get_description()
        }


# ============= PATTERN 3: COMMAND =============
class Command(ABC):
    """Command interface"""
    @abstractmethod
    def execute(self) -> bool:
        pass
    
    @abstractmethod
    def undo(self) -> bool:
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        pass


class Order:
    """Receiver class for commands"""
    def __init__(self, order_id: int, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.beverages: List[Beverage] = []
        self.status: OrderStatus = OrderStatus.PENDING
        self.total: float = 0.0
        self.is_active = True
    
    def add_beverage(self, beverage: Beverage):
        self.beverages.append(beverage)
        self.total += beverage.get_cost()
    
    def remove_beverage(self, beverage: Beverage):
        if beverage in self.beverages:
            self.beverages.remove(beverage)
            self.total -= beverage.get_cost()
    
    def cancel(self):
        self.is_active = False
        self.status = OrderStatus.CANCELLED
    
    def reactivate(self):
        self.is_active = True
        self.status = OrderStatus.PENDING


class PlaceOrderCommand(Command):
    """Command to place an order"""
    def __init__(self, order: Order):
        self.order = order
        self.previous_status = None
    
    def execute(self) -> bool:
        self.previous_status = self.order.status
        self.order.status = OrderStatus.VALIDATED
        print(f"  ✓ Order #{self.order.order_id} placed successfully")
        return True
    
    def undo(self) -> bool:
        self.order.status = self.previous_status
        print(f"  ↶ Order #{self.order.order_id} placement undone")
        return True
    
    def get_description(self) -> str:
        return f"Place order #{self.order.order_id}"


class CancelOrderCommand(Command):
    """Command to cancel an order"""
    def __init__(self, order: Order):
        self.order = order
        self.previous_status = None
        self.was_active = True
    
    def execute(self) -> bool:
        if self.order.status == OrderStatus.COMPLETED:
            print(f"  ✗ Cannot cancel completed order #{self.order.order_id}")
            return False
        
        self.previous_status = self.order.status
        self.was_active = self.order.is_active
        self.order.cancel()
        print(f"  ✓ Order #{self.order.order_id} cancelled")
        return True
    
    def undo(self) -> bool:
        self.order.status = self.previous_status
        self.order.is_active = self.was_active
        print(f"  ↶ Order #{self.order.order_id} cancellation undone")
        return True
    
    def get_description(self) -> str:
        return f"Cancel order #{self.order.order_id}"


class ModifyOrderCommand(Command):
    """Command to modify an order"""
    def __init__(self, order: Order, beverage: Beverage, action: str = "add"):
        self.order = order
        self.beverage = beverage
        self.action = action  # "add" or "remove"
    
    def execute(self) -> bool:
        if self.action == "add":
            self.order.add_beverage(self.beverage)
            print(f"  ✓ Added {self.beverage.name} to order #{self.order.order_id}")
        elif self.action == "remove":
            self.order.remove_beverage(self.beverage)
            print(f"  ✓ Removed {self.beverage.name} from order #{self.order.order_id}")
        return True
    
    def undo(self) -> bool:
        # Reverse the action
        if self.action == "add":
            self.order.remove_beverage(self.beverage)
            print(f"  ↶ Undone: removed {self.beverage.name}")
        elif self.action == "remove":
            self.order.add_beverage(self.beverage)
            print(f"  ↶ Undone: added back {self.beverage.name}")
        return True
    
    def get_description(self) -> str:
        return f"{self.action.capitalize()} {self.beverage.name} to/from order #{self.order.order_id}"


class CommandInvoker:
    """Invoker that executes commands and maintains history"""
    def __init__(self):
        self.history: List[Command] = []
    
    def execute_command(self, command: Command) -> bool:
        if command.execute():
            self.history.append(command)
            return True
        return False
    
    def undo_last_command(self) -> bool:
        if not self.history:
            print("  ✗ No commands to undo")
            return False
        
        command = self.history.pop()
        return command.undo()
    
    def show_history(self):
        print("\n📜 Command History:")
        for i, cmd in enumerate(self.history, 1):
            print(f"  {i}. {cmd.get_description()}")


# ============= PATTERN 4: CHAIN OF RESPONSIBILITY =============
class OrderValidator(ABC):
    """Base validator in the chain"""
    def __init__(self):
        self._next_validator: Optional[OrderValidator] = None
    
    def set_next(self, validator: 'OrderValidator') -> 'OrderValidator':
        self._next_validator = validator
        return validator
    
    @abstractmethod
    def validate(self, order: Order) -> bool:
        pass
    
    def handle(self, order: Order) -> bool:
        if not self.validate(order):
            return False
        
        if self._next_validator:
            return self._next_validator.handle(order)
        
        return True


class ItemCountValidator(OrderValidator):
    """Validates minimum and maximum items"""
    def validate(self, order: Order) -> bool:
        item_count = len(order.beverages)
        if item_count < 1:
            print(f"  ✗ Validation failed: Order must contain at least 1 item")
            return False
        if item_count > 20:
            print(f"  ✗ Validation failed: Order cannot exceed 20 items")
            return False
        print(f"  ✓ Item count validation passed ({item_count} items)")
        return True


class PriceValidator(OrderValidator):
    """Validates order price limits"""
    def validate(self, order: Order) -> bool:
        if order.total < 1.0:
            print(f"  ✗ Validation failed: Minimum order value is $1.00")
            return False
        if order.total > 500.0:
            print(f"  ✗ Validation failed: Maximum order value is $500.00")
            return False
        print(f"  ✓ Price validation passed (${order.total:.2f})")
        return True


class CustomerValidator(OrderValidator):
    """Validates customer information"""
    def validate(self, order: Order) -> bool:
        if not order.customer or not order.customer.name:
            print(f"  ✗ Validation failed: Customer information required")
            return False
        print(f"  ✓ Customer validation passed ({order.customer.name})")
        return True


class AvailabilityValidator(OrderValidator):
    """Validates item availability (simulated)"""
    def validate(self, order: Order) -> bool:
        # Simulate checking inventory
        unavailable_items = []
        for beverage in order.beverages:
            # Simulate: 5% chance item is unavailable
            if beverage.name == "Unicorn Frappuccino":  # Special case for demo
                unavailable_items.append(beverage.name)
        
        if unavailable_items:
            print(f"  ✗ Validation failed: Items unavailable: {', '.join(unavailable_items)}")
            return False
        
        print(f"  ✓ Availability validation passed")
        return True


# ============= PATTERN 5: STATE =============
class OrderState(ABC):
    """Base state for order state machine"""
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
    
    @abstractmethod
    def get_status(self) -> OrderStatus:
        pass


class PendingState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  → Transitioning to VALIDATED state")
        context.set_state(ValidatedState())
    
    def prepare(self, context: 'OrderContext'):
        print("  ✗ Cannot prepare: Order not validated yet")
    
    def ready(self, context: 'OrderContext'):
        print("  ✗ Cannot mark ready: Order not prepared yet")
    
    def complete(self, context: 'OrderContext'):
        print("  ✗ Cannot complete: Order not ready yet")
    
    def cancel(self, context: 'OrderContext'):
        print("  → Order cancelled from PENDING state")
        context.set_state(CancelledState())
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.PENDING


class ValidatedState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  ✗ Order already validated")
    
    def prepare(self, context: 'OrderContext'):
        print("  → Transitioning to PREPARING state")
        context.set_state(PreparingState())
    
    def ready(self, context: 'OrderContext'):
        print("  ✗ Cannot mark ready: Order not prepared yet")
    
    def complete(self, context: 'OrderContext'):
        print("  ✗ Cannot complete: Order not ready yet")
    
    def cancel(self, context: 'OrderContext'):
        print("  → Order cancelled from VALIDATED state")
        context.set_state(CancelledState())
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.VALIDATED


class PreparingState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  ✗ Order already placed")
    
    def prepare(self, context: 'OrderContext'):
        print("  ✗ Order already being prepared")
    
    def ready(self, context: 'OrderContext'):
        print("  → Transitioning to READY state")
        context.set_state(ReadyState())
    
    def complete(self, context: 'OrderContext'):
        print("  ✗ Cannot complete: Order not ready yet")
    
    def cancel(self, context: 'OrderContext'):
        print("  → Order cancelled from PREPARING state (will refund)")
        context.set_state(CancelledState())
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.PREPARING


class ReadyState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  ✗ Order already placed")
    
    def prepare(self, context: 'OrderContext'):
        print("  ✗ Order already prepared")
    
    def ready(self, context: 'OrderContext'):
        print("  ✗ Order already ready")
    
    def complete(self, context: 'OrderContext'):
        print("  → Transitioning to COMPLETED state")
        context.set_state(CompletedState())
    
    def cancel(self, context: 'OrderContext'):
        print("  ✗ Cannot cancel: Order is ready for pickup")
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.READY


class CompletedState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  ✗ Order already completed")
    
    def prepare(self, context: 'OrderContext'):
        print("  ✗ Order already completed")
    
    def ready(self, context: 'OrderContext'):
        print("  ✗ Order already completed")
    
    def complete(self, context: 'OrderContext'):
        print("  ✗ Order already completed")
    
    def cancel(self, context: 'OrderContext'):
        print("  ✗ Cannot cancel: Order already completed")
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.COMPLETED


class CancelledState(OrderState):
    def place(self, context: 'OrderContext'):
        print("  ✗ Cannot place: Order is cancelled")
    
    def prepare(self, context: 'OrderContext'):
        print("  ✗ Cannot prepare: Order is cancelled")
    
    def ready(self, context: 'OrderContext'):
        print("  ✗ Cannot mark ready: Order is cancelled")
    
    def complete(self, context: 'OrderContext'):
        print("  ✗ Cannot complete: Order is cancelled")
    
    def cancel(self, context: 'OrderContext'):
        print("  ✗ Order already cancelled")
    
    def get_status(self) -> OrderStatus:
        return OrderStatus.CANCELLED


class OrderContext:
    """Context for state pattern"""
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
    
    def mark_ready(self):
        self._state.ready(self)
    
    def complete_order(self):
        self._state.complete(self)
    
    def cancel_order(self):
        self._state.cancel(self)
    
    def get_current_status(self) -> OrderStatus:
        return self._state.get_status()


# ============= CLIENT CODE =============
def demonstrate_behavioral_patterns():
    print("=" * 70)
    print("COFFEE SHOP SYSTEM - BEHAVIORAL DESIGN PATTERNS")
    print("=" * 70)
    
    # PATTERN 1: OBSERVER
    print("\n1. OBSERVER PATTERN - Order Status Notifications")
    print("-" * 70)
    
    customer = Customer("Alice Johnson", "alice@email.com")
    kitchen = KitchenDisplay()
    inventory = InventorySystem()
    
    order_subject = OrderSubject(order_id=101)
    order_subject.attach(customer)
    order_subject.attach(kitchen)
    order_subject.attach(inventory)
    
    print("\nSimulating order lifecycle:")
    order_subject.set_status(OrderStatus.VALIDATED, "Order validated and accepted")
    order_subject.set_status(OrderStatus.PREPARING, "Barista started preparing your order")
    order_subject.set_status(OrderStatus.READY, "Your order is ready for pickup!")
    order_subject.set_status(OrderStatus.COMPLETED, "Order completed. Thank you!")
    
    print(f"\n📱 Customer received {len(customer.notifications)} notifications")
    
    # PATTERN 2: STRATEGY
    print("\n\n2. STRATEGY PATTERN - Discount Calculation")
    print("-" * 70)
    
    calculator = PriceCalculator()
    subtotal = 25.50
    
    strategies = [
        ("No discount", NoDiscountStrategy()),
        ("10% off", PercentageDiscountStrategy(10)),
        ("Loyalty points", LoyaltyDiscountStrategy()),
        ("Bulk order", BulkOrderDiscountStrategy()),
        ("Happy hour", HappyHourDiscountStrategy())
    ]
    
    for name, strategy in strategies:
        print(f"\n{name}:")
        calculator.set_strategy(strategy)
        result = calculator.calculate_final_price(
            subtotal, 
            {"loyalty_points": 500, "item_count": 5}
        )
        print(f"  Subtotal: ${result['subtotal']:.2f}")
        print(f"  Discount: -${result['discount']:.2f}")
        print(f"  Final Price: ${result['final_price']:.2f}")
    
    # PATTERN 3: COMMAND
    print("\n\n3. COMMAND PATTERN - Order Operations with Undo")
    print("-" * 70)
    
    customer2 = Customer("Bob Smith", "bob@email.com")
    order1 = Order(201, customer2)
    
    invoker = CommandInvoker()
    
    print("\nExecuting commands:")
    coffee = Beverage("Latte", 4.50, BeverageSize.MEDIUM)
    tea = Beverage("Green Tea", 3.00, BeverageSize.SMALL)
    
    invoker.execute_command(ModifyOrderCommand(order1, coffee, "add"))
    invoker.execute_command(ModifyOrderCommand(order1, tea, "add"))
    invoker.execute_command(PlaceOrderCommand(order1))
    
    print(f"\nOrder total: ${order1.total:.2f}")
    
    print("\nUndoing last command:")
    invoker.undo_last_command()
    
    print("\nCancelling order:")
    invoker.execute_command(CancelOrderCommand(order1))
    
    invoker.show_history()
    
    # PATTERN 4: CHAIN OF RESPONSIBILITY
    print("\n\n4. CHAIN OF RESPONSIBILITY - Order Validation Pipeline")
    print("-" * 70)
    
    # Build validation chain
    item_validator = ItemCountValidator()
    price_validator = PriceValidator()
    customer_validator = CustomerValidator()
    availability_validator = AvailabilityValidator()
    
    item_validator.set_next(price_validator) \
                 .set_next(customer_validator) \
                 .set_next(availability_validator)
    
    # Test valid order
    print("\nValidating Order #301 (Valid):")
    order3 = Order(301, Customer("Charlie", "charlie@email.com"))
    order3.add_beverage(Beverage("Cappuccino", 4.00))
    order3.add_beverage(Beverage("Croissant", 3.50))
    
    result = item_validator.handle(order3)
    print(f"  Final result: {'✓ APPROVED' if result else '✗ REJECTED'}")
    
    # Test invalid order
    print("\nValidating Order #302 (Empty order):")
    order4 = Order(302, Customer("Diana", "diana@email.com"))
    result = item_validator.handle(order4)
    print(f"  Final result: {'✓ APPROVED' if result else '✗ REJECTED'}")
    
    # PATTERN 5: STATE
    print("\n\n5. STATE PATTERN - Order State Machine")
    print("-" * 70)
    
    order5 = Order(401, Customer("Eve", "eve@email.com"))
    order5.add_beverage(Beverage("Mocha", 5.00))
    
    context = OrderContext(order5)
    
    print(f"\nInitial state: {context.get_current_status().value}")
    
    print("\n1. Placing order:")
    context.place_order()
    print(f"   Current state: {context.get_current_status().value}")
    
    print("\n2. Starting preparation:")
    context.start_preparation()
    print(f"   Current state: {context.get_current_status().value}")
    
    print("\n3. Marking as ready:")
    context.mark_ready()
    print(f"   Current state: {context.get_current_status().value}")
    
    print("\n4. Attempting to cancel (should fail):")
    context.cancel_order()
    
    print("\n5. Completing order:")
    context.complete_order()
    print(f"   Current state: {context.get_current_status().value}")
    
    print("\n6. Attempting invalid transitions:")
    context.place_order()  # Should fail
    context.start_preparation()  # Should fail
    
    # COMBINED DEMO
    print("\n\n" + "=" * 70)
    print("INTEGRATED SYSTEM DEMONSTRATION")
    print("=" * 70)
    
    print("\nCreating comprehensive order with all patterns:")
    
    # Create order with Observer
    final_customer = Customer("Frank Wilson", "frank@email.com")
    final_order = Order(501, final_customer)
    order_subject_final = OrderSubject(501)
    order_subject_final.attach(final_customer)
    order_subject_final.attach(kitchen)
    
    # Add items using Command pattern
    invoker_final = CommandInvoker()
    invoker_final.execute_command(ModifyOrderCommand(
        final_order, 
        Beverage("Espresso", 2.50), 
        "add"
    ))
    invoker_final.execute_command(ModifyOrderCommand(
        final_order, 
        Beverage("Latte", 4.50), 
        "add"
    ))
    
    # Validate using Chain of Responsibility
    print("\nValidating order:")
    if item_validator.handle(final_order):
        # Calculate price using Strategy
        print("\nCalculating price with loyalty discount:")
        calc = PriceCalculator(LoyaltyDiscountStrategy())
        price_result = calc.calculate_final_price(
            final_order.total,
            {"loyalty_points": 300, "item_count": 2}
        )
        print(f"  Final price: ${price_result['final_price']:.2f}")
        
        # Process through State machine
        print("\nProcessing order through states:")
        context_final = OrderContext(final_order)
        context_final.place_order()
        order_subject_final.set_status(OrderStatus.VALIDATED, "Order placed successfully")
        
        context_final.start_preparation()
        order_subject_final.set_status(OrderStatus.PREPARING, "Preparing your beverages")
        
        context_final.mark_ready()
        order_subject_final.set_status(OrderStatus.READY, "Order ready for pickup")
        
        context_final.complete_order()
        order_subject_final.set_status(OrderStatus.COMPLETED, "Thank you for your order!")
    
    print("\n" + "=" * 70)
    print("✓ All behavioral patterns demonstrated successfully!")
    print("=" * 70)


if __name__ == "__main__":
    demonstrate_behavioral_patterns()