class Devssh < Formula
  desc "Pure-SSH dev-experience wrapper with port forwarding and notifications"
  homepage "https://github.com/scaryrawr/devssh"
  url "https://github.com/scaryrawr/devssh/archive/9a3e09a35fa59b225b17f155151b64b22ef20e44.tar.gz"
  # Upstream has no releases or tags; version tracks the pinned commit date.
  version "2026.08.01"
  sha256 "2bd85f3e41a1ccb2f8eee6eaaaac422dd5d7947800d85a7251f0303a797873e3"
  # Upstream does not publish license metadata.
  license :cannot_represent
  head "https://github.com/scaryrawr/devssh.git", branch: "main"

  depends_on "go" => :build

  def install
    system "go", "build", *std_go_args, "./cmd/devssh"
  end

  test do
    system bin/"devssh", "--help"
  end
end
