class ActualServer < Formula
  desc "Metal GGUF inference server for oMLX from Actual Computer's llama.cpp fork"
  homepage "https://github.com/actual-computer/actual-cpp"
  url "https://github.com/actual-computer/actual-cpp/archive/174afd6852376db7ff06968df2dfa20706d50beb.tar.gz"
  version "2026.12.19"
  sha256 "3eb57e6031f0c3a1a6e3b3af19485cff0966a8dd300a032eafde64ecc72405df"
  license "MIT"

  depends_on "cmake" => :build
  depends_on arch: :arm64
  depends_on macos: :sequoia

  def install
    system "cmake", "-S", ".", "-B", "build", *std_cmake_args,
           "-DGGML_METAL=ON", "-DGGML_NATIVE=OFF", "-DBUILD_SHARED_LIBS=OFF",
           "-DLLAMA_BUILD_UI=OFF", "-DLLAMA_OPENSSL=OFF"
    system "cmake", "--build", "build", "--target", "actual-server"
    bin.install "build/bin/actual-server"
    pkgshare.install "LICENSE", "licenses"
    Dir["vendor/*/LICENSE", "vendor/hash/*/LICENSE*", "vendor/toks/THIRD_PARTY_NOTICES.md"].each do |path|
      (pkgshare/File.dirname(path)).install path
    end
  end

  test do
    assert_match "--fit-strict", shell_output("#{bin}/actual-server --help 2>&1")
  end
end
