class Node: 
	def __init__(self, key, value): 
		self.key = key 
		self.value = value 
		self.next = None

class HashTable: 
	def __init__(self, capacity): 
		self.capacity = capacity 
		self.size = 0
		self.table = [None] * capacity 

	def _hash(self, key): 
		return hash(key) % self.capacity

	def insert(self, key, value): 
		index = self._hash(key)
		node = self.table[index]
		while node is not None:
			if node.key == key:
				node.value = value
				return
			node = node.next
		new_node = Node(key, value)
		new_node.next = self.table[index]
		self.table[index] = new_node
		self.size += 1

	def search(self, key): 
		index = self._hash(key)
		node = self.table[index]
		while node is not None:
			if node.key == key:
				return node.value
			node = node.next
		raise KeyError(key)

	def remove(self, key): 
		index = self._hash(key)
		node = self.table[index]
		prev = None
		while node is not None:
			if node.key == key:
				if prev is None:
					self.table[index] = node.next
				else:
					prev.next = node.next
				self.size -= 1
				return
			prev = node
			node = node.next
		raise KeyError(key)

	def __len__(self): 
		return self.size

	def __contains__(self, key): 
		try: 
			self.search(key) 
			return True
		except KeyError: 
			return False
