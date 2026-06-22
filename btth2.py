from abc import ABC, abstractmethod


class BaseLesson(ABC):
    platform_name = "Rikkei Academy LMS"
    base_completion_points = 10

    def __init__(self, lesson_code, title):
        self.lesson_code = lesson_code
        self.title = title
        self.__duration_minutes = 0

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        self.__title = " ".join(value.strip().upper().split())

    @property
    def duration_minutes(self):
        return self.__duration_minutes

    def update_duration(self, minutes):
        if minutes <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0")
        self.__duration_minutes = minutes

    @abstractmethod
    def calculate_completion_score(self):
        pass

    @abstractmethod
    def update_content(self, new_data):
        pass

    @staticmethod
    def validate_lesson_code(lesson_code):
        return lesson_code.startswith("LMS") and len(lesson_code) == 10 and lesson_code[3:].isdigit()

    @classmethod
    def update_base_points(cls, new_points):
        cls.base_completion_points = new_points

    def __add__(self, other):
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes + other.duration_minutes

    def __lt__(self, other):
        if not isinstance(other, BaseLesson):
            return NotImplemented
        return self.duration_minutes < other.duration_minutes


class VideoLesson(BaseLesson):

    def __init__(self, lesson_code, title, video_quality="1080p"):
        super().__init__(lesson_code, title)
        self.video_quality = video_quality
        self.view_count = 0

    def calculate_completion_score(self):
        return self.base_completion_points + self.duration_minutes * 0.5

    def update_content(self, new_data):
        self.video_quality = new_data

    def play_video(self):
        self.view_count += 1


class CodingChallenge(BaseLesson):

    def __init__(self, lesson_code, title, number_of_testcases=1, difficulty_multiplier=1.5):
        super().__init__(lesson_code, title)
        self.number_of_testcases = number_of_testcases
        self.difficulty_multiplier = difficulty_multiplier

    def calculate_completion_score(self):
        return self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier

    def update_content(self, new_data):
        if new_data <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0")
        self.number_of_testcases = new_data


class HybridAssessment(VideoLesson, CodingChallenge):

    def __init__(self, lesson_code, title):
        BaseLesson.__init__(self, lesson_code, title)
        self.video_quality = "1080p"
        self.view_count = 0
        self.number_of_testcases = 1
        self.difficulty_multiplier = 1.5

    def calculate_completion_score(self):
        return (self.base_completion_points + self.duration_minutes * 0.5) + (self.base_completion_points * self.number_of_testcases * self.difficulty_multiplier)

    def update_content(self, new_data):
        if new_data <= 0:
            raise ValueError("Thời lượng bài học và thông số kiểm thử không được nhỏ hơn hoặc bằng 0")
        self.number_of_testcases = new_data


class AWSS3StorageService:

    def upload_lesson(self, lesson):
        print("[Hệ thống AWS S3]: Đang khởi tạo luồng băng thông kết nối tới LMS...")
        print("Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học", lesson.lesson_code, "lên cụm máy chủ an toàn.")


class GoogleCloudStorageService:

    def upload_lesson(self, lesson):
        print("[Hệ thống Google Cloud]: Đang khởi tạo luồng băng thông kết nối tới LMS...")
        print("Hệ thống lưu trữ đám mây đã upload toàn bộ tài nguyên của bài học", lesson.lesson_code, "lên cụm máy chủ an toàn.")


def sync_to_cloud(cloud_service, lesson):
    try:
        cloud_service.upload_lesson(lesson)
        print("Xác thực dịch vụ bằng Duck Typing thành công!")
    except AttributeError:
        print("Dịch vụ lưu trữ đám mây không hợp lệ hoặc chưa ký kết chứng chỉ API liên thông")


lessons = []
current_lesson = None

while True:
    print("""
===== RIKKEI ACADEMY LMS SIMULATOR PRO =====
1. Khởi tạo bài học mới
2. Xem thông tin bài học & Kiểm tra MRO
3. Cập nhật thời lượng & Nội dung bài học
4. Xem chi tiết điểm thưởng hoàn thành bài học
5. Kiểm tra gộp thời lượng & So sánh độ dài bài học
6. Đồng bộ bài giảng lên Nền tảng Đám mây
7. Thoát chương trình
============================================
""")

    choice = input("Chọn chức năng (1-7): ")

    match choice:

        case "1":
            print("""
--- CHỌN LOẠI BÀI HỌC KHỞI TẠO ---
1. Video Lesson
2. Coding Challenge
3. Hybrid Assessment
""")

            lesson_type = input("Chọn loại bài học (1-3): ")
            lesson_code = input("Nhập mã bài học 10 ký tự: ")

            if not BaseLesson.validate_lesson_code(lesson_code):
                print("Mã bài học không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng LMS.")
                continue

            title = input("Nhập tiêu đề bài học: ")

            if lesson_type == "1":
                lesson = VideoLesson(lesson_code, title)
                print("Khởi tạo bài học Video thành công!")

            elif lesson_type == "2":
                lesson = CodingChallenge(lesson_code, title)
                print("Khởi tạo Coding Challenge thành công!")

            elif lesson_type == "3":
                lesson = HybridAssessment(lesson_code, title)
                print("Khởi tạo Hybrid Assessment thành công!")

            else:
                print("Loại bài học không hợp lệ!")
                continue

            lessons.append(lesson)
            current_lesson = lesson

            print("Tiêu đề bài học:", lesson.title)

        case "2":

            if current_lesson is None:
                print("Chưa có bài học nào!")
                continue

            print("\n--- THÔNG TIN BÀI HỌC HIỆN TẠI ---")
            print("Loại bài học:", type(current_lesson).__name__)
            print("Nền tảng:", current_lesson.platform_name)
            print("Mã bài học:", current_lesson.lesson_code)
            print("Tiêu đề bài học:", current_lesson.title)
            print("Thời lượng bài học:", current_lesson.duration_minutes, "phút")

            if isinstance(current_lesson, VideoLesson):
                print("Chất lượng video:", current_lesson.video_quality)

            if isinstance(current_lesson, CodingChallenge):
                print("Số lượng testcase lập trình:", current_lesson.number_of_testcases)

            print("\nMRO:")

            for cls in type(current_lesson).mro():
                print(cls.__name__)

        case "3":

            if current_lesson is None:
                print("Chưa có bài học nào!")
                continue

            print("""
1. Giả lập học viên tăng lượt xem video
2. Cập nhật thông số bài học
""")

            action = input("Chọn tác vụ: ")

            try:

                if action == "1":

                    if isinstance(current_lesson, (VideoLesson, HybridAssessment)):
                        current_lesson.play_video()
                        print("Ghi nhận thành công! Học viên đã xem video bài học.")
                        print("Tổng số lượt xem hiện tại:", current_lesson.view_count)
                    else:
                        print("Chức năng chỉ dành cho Video Lesson hoặc Hybrid Assessment.")

                elif action == "2":

                    duration = int(input("Nhập thời lượng bài học (phút): "))
                    current_lesson.update_duration(duration)

                    if isinstance(current_lesson, (CodingChallenge, HybridAssessment)):
                        testcase = int(input("Nhập số lượng testcase: "))
                        current_lesson.update_content(testcase)
                        print("Cập nhật thông số thành công!")
                        print("Số lượng testcase hiện tại:", current_lesson.number_of_testcases)

                    elif isinstance(current_lesson, VideoLesson):
                        quality = input("Nhập chất lượng video mới: ")
                        current_lesson.update_content(quality)
                        print("Cập nhật video thành công!")

            except ValueError as e:
                print(e)

        case "4":

            if current_lesson is None:
                print("Chưa có bài học nào!")
                continue

            score = current_lesson.calculate_completion_score()

            print("\n--- CHI TIẾT ĐIỂM THƯỞNG HOÀN THÀNH ---")
            print("Bài học:", current_lesson.title)
            print("Điểm cơ sở hệ thống:", BaseLesson.base_completion_points)
            print("Thời lượng:", current_lesson.duration_minutes, "phút")

            if isinstance(current_lesson, (CodingChallenge, HybridAssessment)):
                print("Số lượng testcase:", current_lesson.number_of_testcases)

            print("Tổng điểm XP:", score)

        case "5":

            if current_lesson is None or len(lessons) < 2:
                print("Cần ít nhất 2 bài học để so sánh!")
                continue

            available_lessons = []

            print("\nDanh sách bài học:")

            for lesson in lessons:
                if lesson != current_lesson:
                    available_lessons.append(lesson)

            for i, lesson in enumerate(available_lessons):
                print(f"{i + 1}. {lesson.lesson_code} - {lesson.title}")

            try:
                index = int(input("Chọn bài học đối ứng: ")) - 1
                other = available_lessons[index]

                if current_lesson < other:
                    print("[Kết quả So sánh (__lt__)]: Thời lượng bài học A NGẮN HƠN thời lượng bài học B.")
                else:
                    print("[Kết quả So sánh (__lt__)]: Thời lượng bài học A DÀI HƠN hoặc BẰNG bài học B.")

                print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời lượng học tập của cả 2 bài học là: {current_lesson + other} phút.")

            except:
                print("Lựa chọn không hợp lệ!")

        case "6":

            if current_lesson is None:
                print("Chưa có bài học nào!")
                continue

            print("""
--- ĐỒNG BỘ BÀI GIẢNG LÊN NỀN TẢNG ĐÁM MÂY ---
1. AWS S3 Storage
2. Google Cloud Storage
""")

            service_choice = input("Chọn dịch vụ lưu trữ (1-2): ")

            if service_choice == "1":
                service = AWSS3StorageService()

            elif service_choice == "2":
                service = GoogleCloudStorageService()

            else:
                service = object()

            sync_to_cloud(service, current_lesson)

        case "7":
            print("Cảm ơn bạn đã trải nghiệm hệ thống Quản lý Bài học Rikkei Academy LMS Pro!")
            break

        case _:
            print("Vui lòng chọn từ 1 đến 7!")