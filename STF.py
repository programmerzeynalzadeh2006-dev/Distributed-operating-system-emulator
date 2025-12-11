import random
import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg
import matplotlib.pyplot as plt

# تعریف منابع موجود و ظرفیت آنها
RESOURCES = ["CPU", "RAM", "GPU", "Storage", "Network Bandwidth", 
             "IO Devices", "Power", "Cooling", "Latency", "Threads"]

CAPACITIES = {resource: 100 for resource in RESOURCES}  # ظرفیت اولیه هر منبع

# مسیر ذخیره‌سازی وضعیت سیستم
SAVE_FILE = "cloud_state.json"

class CloudSimulator(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)

        self.packages = []  # لیست پکیج‌های اضافه‌شده

        # رابط کاربری
        self.status_label = Label(text="Welcome to the Cloud Optimizer!")
        self.add_widget(self.status_label)

        self.add_button = Button(text="Add Package")
        self.add_button.bind(on_press=self.add_package)
        self.add_widget(self.add_button)

        self.remove_button = Button(text="Remove Package")
        self.remove_button.bind(on_press=self.remove_package)
        self.add_widget(self.remove_button)

        self.save_button = Button(text="Save State")
        self.save_button.bind(on_press=self.save_state)
        self.add_widget(self.save_button)

        self.load_button = Button(text="Load State")
        self.load_button.bind(on_press=self.load_state)
        self.add_widget(self.load_button)

        self.resource_label = Label(text="Resources Allocated: None")
        self.add_widget(self.resource_label)

        self.progress_layout = BoxLayout(size_hint=(1, 0.2))
        self.progress_bars = {}
        for resource in RESOURCES:
            bar = ProgressBar(max=100, value=0)
            self.progress_bars[resource] = bar
            self.progress_layout.add_widget(bar)
        self.add_widget(self.progress_layout)

        self.chart_button = Button(text="Show Resource Usage Chart")
        self.chart_button.bind(on_press=self.show_chart)
        self.add_widget(self.chart_button)

    def add_package(self, instance):
        if len(self.packages) >= 5:  # محدودیت تعداد پکیج‌ها
            self.status_label.text = "Cannot add more packages (limit reached)!"
            return

        selected_services = random.sample(RESOURCES, k=5)
        resource_usage = {service: random.randint(10, 30) for service in selected_services}

        # بررسی ظرفیت منابع
        for service, usage in resource_usage.items():
            if CAPACITIES[service] - usage < 0:
                self.status_label.text = f"Not enough capacity for {service}!"
                return

        # تخصیص منابع
        for service, usage in resource_usage.items():
            CAPACITIES[service] -= usage

        self.packages.append(resource_usage)
        self.resource_label.text = f"Packages: {len(self.packages)}"
        self.update_progress_bars()
        self.status_label.text = "Package Added Successfully!"

    def remove_package(self, instance):
        if not self.packages:
            self.status_label.text = "No packages to remove!"
            return

        removed_package = self.packages.pop()
        for service, usage in removed_package.items():
            CAPACITIES[service] += usage

        self.resource_label.text = f"Packages: {len(self.packages)}"
        self.update_progress_bars()
        self.status_label.text = "Package Removed Successfully!"

    def update_progress_bars(self):
        for resource, bar in self.progress_bars.items():
            bar.value = 100 - CAPACITIES[resource]

    def save_state(self, instance):
        with open(SAVE_FILE, "w") as f:
            json.dump({"packages": self.packages, "capacities": CAPACITIES}, f)
        self.status_label.text = "State Saved Successfully!"

    def load_state(self, instance):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                self.packages = data["packages"]
                global CAPACITIES
                CAPACITIES = data["capacities"]
            self.resource_label.text = f"Packages: {len(self.packages)}"
            self.update_progress_bars()
            self.status_label.text = "State Loaded Successfully!"
        except FileNotFoundError:
            self.status_label.text = "No saved state found!"

    def show_chart(self, instance):
        labels = RESOURCES
        used = [100 - CAPACITIES[res] for res in RESOURCES]
        available = [CAPACITIES[res] for res in RESOURCES]

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(labels, used, label="Used", color='red')
        ax.bar(labels, available, bottom=used, label="Available", color='green')
        ax.set_ylabel("Capacity (%)")
        ax.set_title("Resource Usage")
        ax.legend()

        popup = Popup(title="Resource Usage Chart",
                      content=FigureCanvasKivyAgg(fig.canvas),
                      size_hint=(0.9, 0.9))
        popup.open()

class CloudApp(App):
    def build(self):
        return CloudSimulator()

if __name__ == "__main__":
    CloudApp().run()
