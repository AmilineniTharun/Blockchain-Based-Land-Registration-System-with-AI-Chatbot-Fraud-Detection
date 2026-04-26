// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract LandRegistry {
    struct Land {
        uint256 id;
        string location;
        uint256 area;
        uint256 price;
        string ipfsHash;
        address owner;
        bool registered;
    }

    mapping(uint256 => Land) public lands;
    event LandRegistered(uint256 indexed landId, address indexed owner, string location, uint256 area, uint256 price, string ipfsHash);
    event LandTransferred(uint256 indexed landId, address indexed from, address indexed to);

    function registerLand(uint256 _id, string memory _location, uint256 _area, uint256 _price, string memory _ipfsHash) public {
        require(!lands[_id].registered, "Land already registered");
        lands[_id] = Land(_id, _location, _area, _price, _ipfsHash, msg.sender, true);
        emit LandRegistered(_id, msg.sender, _location, _area, _price, _ipfsHash);
    }

    function transferLand(uint256 _id, address _to) public {
        require(lands[_id].registered, "Land not registered");
        require(lands[_id].owner == msg.sender, "Only owner can transfer");
        address oldOwner = lands[_id].owner;
        lands[_id].owner = _to;
        emit LandTransferred(_id, oldOwner, _to);
    }
    
    function getLand(uint256 _id) public view returns (uint256, string memory, uint256, uint256, address, bool) {
        Land memory l = lands[_id];
        return (l.id, l.location, l.area, l.price, l.owner, l.registered);
    }
}
