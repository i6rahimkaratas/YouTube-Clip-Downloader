import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import yt_dlp
import os
import subprocess
import threading

class YouTubeClipDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Video Kesit İndirici")
        self.root.geometry("600x450")
        self.root.resizable(False, False)
        
        # Ana frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # YouTube Link
        ttk.Label(main_frame, text="YouTube Linki:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.url_entry = ttk.Entry(main_frame, width=60)
        self.url_entry.grid(row=1, column=0, columnspan=2, pady=5)
        
        # Başlangıç Zamanı
        ttk.Label(main_frame, text="Başlangıç Zamanı (SS:DD:SS):", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=5)
        time_frame1 = ttk.Frame(main_frame)
        time_frame1.grid(row=3, column=0, sticky=tk.W, pady=5)
        
        self.start_hour = ttk.Spinbox(time_frame1, from_=0, to=23, width=5, format="%02.0f")
        self.start_hour.set("00")
        self.start_hour.pack(side=tk.LEFT)
        ttk.Label(time_frame1, text=":").pack(side=tk.LEFT, padx=2)
        
        self.start_min = ttk.Spinbox(time_frame1, from_=0, to=59, width=5, format="%02.0f")
        self.start_min.set("00")
        self.start_min.pack(side=tk.LEFT)
        ttk.Label(time_frame1, text=":").pack(side=tk.LEFT, padx=2)
        
        self.start_sec = ttk.Spinbox(time_frame1, from_=0, to=59, width=5, format="%02.0f")
        self.start_sec.set("00")
        self.start_sec.pack(side=tk.LEFT)
        
        # Bitiş Zamanı
        ttk.Label(main_frame, text="Bitiş Zamanı (SS:DD:SS):", font=("Arial", 10, "bold")).grid(row=4, column=0, sticky=tk.W, pady=5)
        time_frame2 = ttk.Frame(main_frame)
        time_frame2.grid(row=5, column=0, sticky=tk.W, pady=5)
        
        self.end_hour = ttk.Spinbox(time_frame2, from_=0, to=23, width=5, format="%02.0f")
        self.end_hour.set("00")
        self.end_hour.pack(side=tk.LEFT)
        ttk.Label(time_frame2, text=":").pack(side=tk.LEFT, padx=2)
        
        self.end_min = ttk.Spinbox(time_frame2, from_=0, to=59, width=5, format="%02.0f")
        self.end_min.set("00")
        self.end_min.pack(side=tk.LEFT)
        ttk.Label(time_frame2, text=":").pack(side=tk.LEFT, padx=2)
        
        self.end_sec = ttk.Spinbox(time_frame2, from_=0, to=59, width=5, format="%02.0f")
        self.end_sec.set("30")
        self.end_sec.pack(side=tk.LEFT)
        
        # Kalite Seçimi
        ttk.Label(main_frame, text="Video Kalitesi:", font=("Arial", 10, "bold")).grid(row=6, column=0, sticky=tk.W, pady=5)
        self.quality_var = tk.StringVar(value="1080p")
        quality_frame = ttk.Frame(main_frame)
        quality_frame.grid(row=7, column=0, sticky=tk.W, pady=5)
        
        qualities = ["2160p (4K)", "1440p", "1080p", "720p", "480p", "360p", "En İyi Kalite"]
        self.quality_combo = ttk.Combobox(quality_frame, textvariable=self.quality_var, values=qualities, width=20, state="readonly")
        self.quality_combo.set("1080p")
        self.quality_combo.pack(side=tk.LEFT)
        
        # Kayıt Yeri
        ttk.Label(main_frame, text="Kayıt Klasörü:", font=("Arial", 10, "bold")).grid(row=8, column=0, sticky=tk.W, pady=5)
        folder_frame = ttk.Frame(main_frame)
        folder_frame.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.folder_entry = ttk.Entry(folder_frame, width=45)
        self.folder_entry.insert(0, os.path.expanduser("~/Downloads"))
        self.folder_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(folder_frame, text="Gözat", command=self.browse_folder).pack(side=tk.LEFT)
        
        # İndir Butonu
        self.download_btn = ttk.Button(main_frame, text="İndir", command=self.start_download, style="Accent.TButton")
        self.download_btn.grid(row=10, column=0, pady=20)
        
        # Progress Bar
        self.progress = ttk.Progressbar(main_frame, length=550, mode='indeterminate')
        self.progress.grid(row=11, column=0, columnspan=2, pady=5)
        
        # Durum Label
        self.status_label = ttk.Label(main_frame, text="", foreground="blue")
        self.status_label.grid(row=12, column=0, columnspan=2)
        
    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_entry.delete(0, tk.END)
            self.folder_entry.insert(0, folder)
    
    def get_quality_format(self):
        quality = self.quality_var.get()
        quality_map = {
            "2160p (4K)": "bestvideo[height<=2160]+bestaudio/best",
            "1440p": "bestvideo[height<=1440]+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best",
            "720p": "bestvideo[height<=720]+bestaudio/best",
            "480p": "bestvideo[height<=480]+bestaudio/best",
            "360p": "bestvideo[height<=360]+bestaudio/best",
            "En İyi Kalite": "bestvideo+bestaudio/best"
        }
        return quality_map.get(quality, "bestvideo[height<=1080]+bestaudio/best")
    
    def time_to_seconds(self, hour, minute, second):
        return int(hour) * 3600 + int(minute) * 60 + int(second)
    
    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("Hata", "Lütfen YouTube linkini girin!")
            return
        
        start_time = self.time_to_seconds(
            self.start_hour.get(),
            self.start_min.get(),
            self.start_sec.get()
        )
        
        end_time = self.time_to_seconds(
            self.end_hour.get(),
            self.end_min.get(),
            self.end_sec.get()
        )
        
        if end_time <= start_time:
            messagebox.showerror("Hata", "Bitiş zamanı başlangıç zamanından büyük olmalıdır!")
            return
        
        # Thread ile indirmeyi başlat
        thread = threading.Thread(target=self.download_clip, args=(url, start_time, end_time))
        thread.daemon = True
        thread.start()
    
    def download_clip(self, url, start_time, end_time):
        self.download_btn.config(state="disabled")
        self.progress.start()
        self.status_label.config(text="Video indiriliyor...")
        
        try:
            output_dir = self.folder_entry.get()
            temp_video = os.path.join(output_dir, "temp_full_video.mp4")
            
            ydl_opts = {
                'format': self.get_quality_format(),
                'outtmpl': temp_video,
                'quiet': False,
            }
            
            # Videoyu indir
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                video_title = info.get('title', 'video').replace('/', '_').replace('\\', '_')
            
            self.status_label.config(text="Video kesiliyor...")
            
            # FFmpeg ile kesme işlemi
            duration = end_time - start_time
            output_file = os.path.join(output_dir, f"{video_title}_kesit.mp4")
            
            cmd = [
                'ffmpeg',
                '-i', temp_video,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c', 'copy',
                '-y',
                output_file
            ]
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            # Geçici dosyayı sil
            if os.path.exists(temp_video):
                os.remove(temp_video)
            
            self.progress.stop()
            self.status_label.config(text=f"✓ İndirme tamamlandı: {os.path.basename(output_file)}", foreground="green")
            messagebox.showinfo("Başarılı", f"Video başarıyla indirildi!\n\n{output_file}")
            
        except Exception as e:
            self.progress.stop()
            self.status_label.config(text="✗ İndirme başarısız!", foreground="red")
            messagebox.showerror("Hata", f"Bir hata oluştu:\n{str(e)}")
        
        finally:
            self.download_btn.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = YouTubeClipDownloader(root)
    root.mainloop()
