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
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.34/deb/Release.key | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.34/deb/ /' | sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-get install -y kubelet kubeadm kubectl
sudo sysctl -w net.ipv4.ip_forward=1
sudo apt-mark hold kubelet kubeadm kubectl
kubeadm version

kubectl apply -f https://raw.githubusercontent.com/coreos/flannel/master/Documentation/kube-flannel.yml

cp@controlplane:~$ kubectl get nodes
NAME           STATUS   ROLES           AGE   VERSION
controlplane   Ready    control-plane   15m   v1.34.13

sudo kubeadm token create --print-join-command

sudo kubeadm init \
  --apiserver-advertise-address=192.168.56.101 \
  --pod-network-cidr=10.244.0.0/16
Worker Node

kubectl join 

cp@controlplane:~$ kubectl get nodes -o wide
NAME           STATUS   ROLES           AGE   VERSION    INTERNAL-IP      EXTERNAL-IP   OS-IMAGE             KERNEL-VERSION     CONTAINER-RUNTIME
controlplane   Ready    control-plane   15m   v1.34.13   192.168.56.101   <none>        Ubuntu 26.04.1 LTS   7.0.0-48-generic   containerd://2.2.2
workernode     Ready    <none>          13m   v1.34.13   192.168.56.102   <none>        Ubuntu 26.04.1 LTS   7.0.0-56-generic   containerd://2.2.2