class Blood < Formula
  desc "Compiler and standard library for the Blood programming language"
  homepage "https://github.com/anomalyco/blood"
  url "https://github.com/anomalyco/blood/releases/download/v0.0.19/blood-0.0.19-macos-arm64.tar.gz"
  sha256 "7cbb55dae59d7224e2d1fb1c6a204a4d360105c258f7a8a0e463637ced922128"
  license "MIT"

  depends_on arch: :arm64
  depends_on macos: :sequoia

  skip_clean "libexec"

  def install
    libexec.install "blood", "blood-dev", "std-store", "share"
    bin.install_symlink libexec/"blood", libexec/"blood-dev"
    prefix.install "THIRD-PARTY-NOTICES.md", "UNICODE-LICENSE.txt"
  end

  test do
    system bin/"blood", "new", "hello"
    cd "hello" do
      system bin/"blood", "build", "-o", "hello"
      assert_match "hello", shell_output("./hello").downcase
    end
  end
end
