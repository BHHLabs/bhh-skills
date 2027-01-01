# Animation theo sprite frame và keyframe

Bản 0.5 hỗ trợ chuyển động tạo từ bộ ảnh pose, không chỉ di chuyển một ảnh tĩnh. Vẽ bộ asset theo cùng người, trang phục, kích thước, góc nhìn và pivot chân. Với một động tác đi bộ, dùng ít nhất các pose chạm đất, chuyển chân, chạm đất chân đối diện, chuyển chân đối diện; kiểm từng ảnh trước khi lặp. Với chạy, nhảy, vẫy tay, cầm đồ, attack hoặc động tác khác, tạo chuỗi pose riêng. Không tự suy ra khung hình bị thiếu.

## Khai báo

- `assets`: ID từng frame trỏ ảnh có alpha thật.
- `actors`: ngoài sprite nghỉ, thêm `animations` ánh xạ tên động tác tới `{"frames":["walk-1","walk-2","walk-3","walk-4"],"fps":8,"loop":true}`. 1–48 frame mỗi chuỗi; FPS 1–24. Dùng loop false cho động tác một lần.
- `cast.action_track`: danh sách `{"start":0,"end":3,"action":"walk"}` theo thời gian cục bộ trong cảnh; không chồng nhau. Hết track quay về action cơ sở.
- `cast.keyframes`: mốc đầu tiên t=0, mỗi mốc có t,x,y, tùy chọn scale và opacity; nội suy tuyến tính. Tọa độ chân theo khung 360×640. Dùng y thấp/cao để mô tả nhảy lên/rơi xuống; không chỉ đổi frame.
- TTS `speech` vẫn tạo từ audio thực. Khi action idle/talk và có talk sprite hoặc chuỗi talk, renderer dùng pose miệng đang nói. Khi nhân vật đang đi/chạy, body cycle được giữ nguyên; nếu muốn vừa đi vừa nói, vẽ chuỗi tương ứng riêng và gán action track. Không ghép các bộ phận giả hoặc tuyên bố lip-sync từng âm.

```bash
python scripts/render.py assets/mau-animation.json --validate
python scripts/render.py assets/mau-animation.json --preview 1.2 --out pose.png
python scripts/render.py assets/mau-animation.json --out walk.mp4 --width 720 --fps 24
```

Bộ mẫu có 4 pose bước đi được tạo từ thiết kế Nam đã có, camera 2.5D, hai cảnh với track walk → idle, giỏ và quần áo nhất quán. TTS là tùy chọn. Vẫn chưa có rig xương, IK, nội suy hình thái hoặc hoạt ảnh quần áo vật lý. Muốn chuyển động phức tạp phải vẽ thêm frame hoặc dùng công cụ rig phù hợp; không gọi tween vị trí là chạy chân thật.

Từ v0.6.0: attachment_track hỗ trợ đạo cụ đi theo actor hoặc đổi người cầm; mouth_track theo WAV, mouth_poses tùy chọn. require_motion kiểm pose/đạo cụ thật, không coi camera là chuyển động thân thể. Xem [timeline](timeline.md) và [tiêu chuẩn phim](film-standards.md).
