class Blood < Formula
  desc "Compiler and standard library for the Blood programming language"
  homepage "https://github.com/anomalyco/blood"
  url "https://github.com/anomalyco/blood/releases/download/v0.0.22/blood-0.0.22-macos-arm64.tar.gz"
  sha256 "c25990eff1787df0a1be04a66173f5f46c32d0c9c90766ec3b28a70d6f17d5c4"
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
