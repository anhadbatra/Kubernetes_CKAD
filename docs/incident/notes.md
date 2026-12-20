1. Create Control Plane VM 
sudo apt-get update
sudo apt-get install -y containerd
configure containerd to use systemd as its cgroup driver, which is the recommended configuration when running Kubernetes with kubeadm on Linux
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
sudo systemctl restart containerd
Step 4: Install kubeadm, kubelet and kubectl
sudo apt-get install -y apt-transport-https ca-certificates curl gpg
