class Blood < Formula
  desc "Compiler and standard library for the Blood programming language"
  homepage "https://github.com/anomalyco/blood"
  url "https://github.com/anomalyco/blood/releases/download/v0.0.20/blood-0.0.20-macos-arm64.tar.gz"
  sha256 "37dc883a2d77a5331526331da3afc10ed796ebaae739c5d676e05614f3cd4d92"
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
