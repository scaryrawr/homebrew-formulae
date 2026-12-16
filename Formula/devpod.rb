class Devpod < Formula
  desc "Codespaces-like tool for reproducible developer environments"
  homepage "https://github.com/scaryrawr/devpod"
  version "0.0.7"
  license "MPL-2.0"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/devpod-darwin-arm64"
      sha256 "5a8cadec2c97eecf8e2951d85172a1039386f6b1ee8184e5c5b2301fff81c895"

      resource "desktop" do
        url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/desktop-darwin-arm64-DevPod_0.0.7_aarch64.dmg"
        sha256 "30c2118b1271ec885b4ca63919701cf77253c8c8a3c6fb5be89da42a714aa31e"
      end
    elsif Hardware::CPU.intel?
      url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/devpod-darwin-amd64"
      sha256 "0de05d6939d2d9d1ea3546c492f21e4933c1f16b3b6b7c30a0ef05eee58cb275"

      resource "desktop" do
        url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/desktop-darwin-amd64-DevPod_0.0.7_x64.dmg"
        sha256 "0b258758d532f4a0c34ab9ab915a31dc1127fd5d8deabb5886ecabfeefa99ab9"
      end
    end
  end

  on_linux do
    if Hardware::CPU.arm? && Hardware::CPU.is_64_bit?
      url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/devpod-linux-arm64"
      sha256 "2f5e8550bb6899356be701b03d5b209192da09b6100bfec79966d921088c9e08"
    elsif Hardware::CPU.intel? && Hardware::CPU.is_64_bit?
      url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/devpod-linux-amd64"
      sha256 "9ce7a1ae8724ac437fa9667e382b6a03b4cdac50a174f1ff528ddffbfc4c3f44"

      resource "desktop" do
        url "https://github.com/scaryrawr/devpod/releases/download/v0.0.7/desktop-linux-amd64-DevPod_0.0.7_amd64.AppImage"
        sha256 "1f55ef90fa9d7da5966255293cca2463f4a8298218c2642227569881f01c0579"
      end
    end
  end

  def install
    bin.install Dir["devpod-*"].first => "devpod"

    return if resources.empty?

    resource("desktop").stage do
      if OS.mac?
        prefix.install "DevPod.app"
        (bin/"devpod-desktop").write_env_script prefix/"DevPod.app/Contents/MacOS/DevPod Desktop", {}
      else
        appimage = Dir["*.AppImage"].fetch(0)
        chmod 0755, appimage
        icon = "icons/hicolor/128x128/apps/dev-pod-desktop.png"
        system "./#{appimage}", "--appimage-extract", "DevPod.desktop"
        system "./#{appimage}", "--appimage-extract", "usr/share/#{icon}"
        libexec.install appimage => "DevPod.AppImage"
        (bin/"devpod-desktop").write_env_script libexec/"DevPod.AppImage", "--appimage-extract-and-run", {}
        (share/"applications").install "squashfs-root/DevPod.desktop"
        (share/File.dirname(icon)).install "squashfs-root/usr/share/#{icon}"
        inreplace share/"applications/DevPod.desktop", "Exec=dev-pod-desktop", "Exec=#{opt_bin}/devpod-desktop"
        inreplace share/"applications/DevPod.desktop", "Icon=dev-pod-desktop",
                  "Icon=#{opt_share}/#{icon}"
      end
    end
  end

  def caveats
    if OS.mac?
      <<~EOS
        Launch the desktop app with devpod-desktop.
        To make DevPod available in Applications:
          ln -s "#{opt_prefix}/DevPod.app" "/Applications/DevPod.app"
      EOS
    elsif Hardware::CPU.intel? && Hardware::CPU.is_64_bit?
      <<~EOS
        Launch the desktop app with devpod-desktop (requires a graphical session).
        To add DevPod to your desktop application menu:
          mkdir -p ~/.local/share/applications
          ln -s "#{opt_share}/applications/DevPod.desktop" ~/.local/share/applications/DevPod.desktop
      EOS
    end
  end

  test do
    system bin/"devpod", "version"
    if OS.mac?
      assert_path_exists prefix/"DevPod.app/Contents/MacOS/DevPod Desktop"
      assert_path_exists bin/"devpod-desktop"
    elsif Hardware::CPU.intel?
      assert_predicate libexec/"DevPod.AppImage", :executable?
      assert_predicate bin/"devpod-desktop", :executable?
      assert_path_exists share/"applications/DevPod.desktop"
      assert_path_exists share/"icons/hicolor/128x128/apps/dev-pod-desktop.png"
      system libexec/"DevPod.AppImage", "--appimage-version"
    end
  end
end
